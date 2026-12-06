
# Group Members: Lastazia Dickens and Jonathan Haynes
# Date: December 5, 2026
# Project: GitHub Archive Hub - Neo4j Integration
# Objective: Create a Python application that uses Neo4j
# to import, manage, and analyze GitHub Archive data.

from neo4j import GraphDatabase
import json
import os
from uuid import uuid4


# Connection information for local database
URI = "bolt://127.0.0.1:7687"
DATABASE = "neo4j"

# Authentication details
username = input("Enter Neo4j username: ")
password = input("Enter Neo4j password: ")

AUTH = (username, password)

# Connect to the local database
driver = GraphDatabase.driver(URI, auth=AUTH)

# Verify database connection
try:
    driver.verify_connectivity()
    print("Successfully connected to Neo4j!")

except Exception as e:
    print(f"Connection error: {e}")
    driver.close()
    raise SystemExit


# Establish database structure
def setup_database():
    with driver.session(database=DATABASE) as session:

        # Prevent duplicate commit IDs
        session.run("""
            CREATE CONSTRAINT commit_id IF NOT EXISTS
            FOR (c:Commit) REQUIRE c.id IS UNIQUE
        """).consume()

        # Prevent duplicate repository names
        session.run("""
            CREATE CONSTRAINT repository_name IF NOT EXISTS
            FOR (r:Repository) REQUIRE r.name IS UNIQUE
        """).consume()

        # Improve contributor lookup performance
        session.run("""
            CREATE INDEX contributor_lookup IF NOT EXISTS
            FOR (a:Contributor) ON (a.name, a.email)
        """).consume()

    print("Database structure initialized successfully!")


# Import JSON data into Neo4j
def import_json():
    filename = input("Enter JSON filename: ").strip().strip('"')

    # Allow a filename or full file path
    if not os.path.isabs(filename):
        filename = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            filename
        )

    if not os.path.exists(filename):
        print("File not found.")
        return

    count = 0
    batch = []

    # Create nodes and relationships
    query = """
        UNWIND $records AS record

        MERGE (a:Contributor {
            name: record.author_name,
            email: record.author_email
        })

        CREATE (c:Commit {
            id: record.id,
            commit_hash: record.commit_hash,
            message: record.message,
            raw_data: record.raw_data
        })

        CREATE (a)-[:AUTHORED]->(c)

        WITH c, record
        UNWIND record.repo_name AS repo

        MERGE (r:Repository {name: repo})
        MERGE (c)-[:BELONGS_TO]->(r)
    """

    try:
        with driver.session(database=DATABASE) as session:

            # Read JSON data from the file
            with open(filename, "r", encoding="utf-8") as file:

                for line in file:

                    if not line.strip():
                        continue

                    data = json.loads(line)
                    author = data.get("author") or {}
                    repositories = data.get("repo_name") or []

                    if isinstance(repositories, str):
                        repositories = [repositories]

                    batch.append({
                        "id": str(uuid4()),
                        "author_name": author.get("name") or "Unknown",
                        "author_email": author.get("email") or "",
                        "commit_hash": data.get("commit") or "",
                        "message": data.get("message") or "",
                        "repo_name": repositories,
                        "raw_data": json.dumps(data)
                    })

                    # Import records in batches of 100
                    if len(batch) == 100:
                        session.run(query, records=batch).consume()
                        count += len(batch)
                        batch.clear()

                        print(f"{count} records imported...")

                # Import remaining records
                if batch:
                    session.run(query, records=batch).consume()
                    count += len(batch)

        print(f"{count} records imported successfully!")

    except json.JSONDecodeError:
        print("Invalid JSON data.")
        print(f"{count} records imported before the error.")

    except Exception as e:
        print(f"Import error: {e}")
        print(f"{count} records imported before the error.")


# Create a new commit record
def create_commit():
    try:
        author_name = input("Enter contributor name: ").strip()
        author_email = input("Enter contributor email: ").strip()
        commit_hash = input("Enter commit hash: ").strip()
        message = input("Enter commit message: ").strip()
        repo_name = input("Enter repository name: ").strip()

        if not author_name or not commit_hash or not repo_name:
            print("Contributor name, commit hash, and repository are required.")
            return

        # Generate a unique commit ID
        commit_id = str(uuid4())

        # Create nodes and connect relationships
        query = """
            MERGE (a:Contributor {
                name: $author_name,
                email: $author_email
            })

            CREATE (c:Commit {
                id: $id,
                commit_hash: $commit_hash,
                message: $message
            })

            MERGE (r:Repository {name: $repo_name})

            CREATE (a)-[:AUTHORED]->(c)
            CREATE (c)-[:BELONGS_TO]->(r)
        """

        with driver.session(database=DATABASE) as session:
            session.run(
                query,
                id=commit_id,
                author_name=author_name,
                author_email=author_email,
                commit_hash=commit_hash,
                message=message,
                repo_name=repo_name
            ).consume()

        print("Commit created successfully!")
        print(f"Commit ID: {commit_id}")

    except Exception as e:
        print(f"Create error: {e}")


# Retrieve an existing commit record
def read_commit():
    try:
        commit_id = input("Enter commit ID: ").strip()

        query = """
            MATCH (a:Contributor)-[:AUTHORED]->(c:Commit)
            WHERE c.id = $id

            RETURN c.id AS id,
                   c.commit_hash AS commit_hash,
                   c.message AS message,
                   a.name AS author_name,
                   a.email AS author_email
        """

        with driver.session(database=DATABASE) as session:
            record = session.run(query, id=commit_id).single()

            if record:
                print("\nCommit Information")
                print("------------------------------")
                print("Commit ID:", record["id"])
                print("Commit Hash:", record["commit_hash"])
                print("Contributor:", record["author_name"])
                print("Email:", record["author_email"])
                print("Message:", record["message"])

                # Retrieve repositories connected to the commit
                repo_query = """
                    MATCH (c:Commit)-[:BELONGS_TO]->(r:Repository)
                    WHERE c.id = $id
                    RETURN r.name AS repository
                """

                repositories = session.run(
                    repo_query,
                    id=commit_id
                )

                print("Repositories:")

                for repo in repositories:
                    print(repo["repository"])

            else:
                print("Commit not found.")

    except Exception as e:
        print(f"Read error: {e}")


# Update an existing commit record
def update_commit():
    try:
        commit_id = input("Enter commit ID: ").strip()
        new_message = input("Enter new commit message: ").strip()

        if not new_message:
            print("Commit message cannot be empty.")
            return

        query = """
            MATCH (c:Commit)
            WHERE c.id = $id
            SET c.message = $message
            RETURN c.id AS id
        """

        with driver.session(database=DATABASE) as session:
            record = session.run(
                query,
                id=commit_id,
                message=new_message
            ).single()

        if record:
            print("Commit updated successfully!")

        else:
            print("Commit not found.")

    except Exception as e:
        print(f"Update error: {e}")


# Delete an existing commit record
def delete_commit():
    try:
        commit_id = input("Enter commit ID: ").strip()

        confirm = input(
            "Are you sure you want to delete this commit? (y/n): "
        ).strip().lower()

        if confirm != "y":
            print("Delete operation canceled.")
            return

        # Delete the commit and its relationships
        query = """
            MATCH (c:Commit)
            WHERE c.id = $id
            DETACH DELETE c
        """

        with driver.session(database=DATABASE) as session:
            result = session.run(query, id=commit_id).consume()

        if result.counters.nodes_deleted > 0:
            print("Commit deleted successfully!")

        else:
            print("Commit not found.")

    except Exception as e:
        print(f"Delete error: {e}")


# Display 10 sample commit records
def view_commits():
    try:
        query = """
            MATCH (a:Contributor)-[:AUTHORED]->(c:Commit)

            RETURN c.id AS id,
                   a.name AS author_name,
                   c.message AS message

            LIMIT 10
        """

        with driver.session(database=DATABASE) as session:
            records = list(session.run(query))

        if not records:
            print("No commit records found.")
            return

        for record in records:
            print("\n------------------------------")
            print("Commit ID:", record["id"])
            print("Contributor:", record["author_name"])
            # Shorten the message for easier viewing
            message = record["message"] or ""

            if len(message) > 100:
                message = message[:100] + "..."

            print("Message:", message)

    except Exception as e:
        print(f"Read error: {e}")


# Display total number of commit records
def count_commits():
    try:
        query = """
            MATCH (c:Commit)
            RETURN COUNT(c) AS total
        """

        with driver.session(database=DATABASE) as session:
            record = session.run(query).single()

        print("Total commit records:", record["total"])

    except Exception as e:
        print(f"Count error: {e}")

# Feature 1 - Most Active Contributors
def most_active_contributors():
    try:
        # Rank contributors by their total number of commits
        query = """
            MATCH (a:Contributor)-[:AUTHORED]->(c:Commit)
            RETURN a.name AS contributor,
                   COUNT(c) AS commits
            ORDER BY commits DESC
            LIMIT 10
        """

        with driver.session(database=DATABASE) as session:
            results = session.run(query)

            print("\n===== Most Active Contributors =====")

            for record in results:
                print(
                    f"{record['contributor']}: "
                    f"{record['commits']} commits"
                )

    except Exception as e:
        print(f"Contributor analysis error: {e}")

# Feature 2 - Most Active Repositories
def most_active_repositories():
    try:
        # Rank repositories by their total number of commits
        query = """
            MATCH (r:Repository)<-[:BELONGS_TO]-(c:Commit)
            RETURN r.name AS repository,
                   COUNT(c) AS commits
            ORDER BY commits DESC
            LIMIT 10
        """

        with driver.session(database=DATABASE) as session:
            results = session.run(query)

            print("\n===== Most Active Repositories =====")

            for record in results:
                print(
                    f"{record['repository']}: "
                    f"{record['commits']} commits"
                )

    except Exception as e:
        print(f"Repository analysis error: {e}")

# Feature 3 - Contributor Collaboration
def contributor_collaboration():
    try:
        # Find contributors who have committed to the same repositories
        query = """
            MATCH (a:Contributor)-[:AUTHORED]->(:Commit)
                  -[:BELONGS_TO]->(r:Repository)
                  <-[:BELONGS_TO]-(:Commit)<-[:AUTHORED]-(b:Contributor)

            WHERE a.name < b.name

            RETURN a.name AS contributor1,
                   b.name AS contributor2,
                   COUNT(DISTINCT r) AS shared_repositories

            ORDER BY shared_repositories DESC
            LIMIT 10
        """

        with driver.session(database=DATABASE) as session:
            results = session.run(query)

            print("\n===== Contributor Collaboration =====")
            print("Contributors with shared repositories:")

            for record in results:
                print(
                    f"{record['contributor1']} and "
                    f"{record['contributor2']}: "
                    f"{record['shared_repositories']} shared repositories"
                )

    except Exception as e:
        print(f"Collaboration analysis error: {e}")


# Interactive application menu
def main():

    while True:
        print("\n================================")
        print("GitHub Archive Hub - Neo4j")
        print("================================")
        print("1. Import JSON Data")
        print("2. Create Commit")
        print("3. View and Read Commits")
        print("4. Update Commit")
        print("5. Delete Commit")
        print("6. Most Active Contributors")
        print("7. Most Active Repositories")
        print("8. Contributor Collaboration")
        print("9. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            import_json()

        elif choice == "2":
            create_commit()

        elif choice == "3":
            count_commits()
            view_commits()

            answer = input(
                "\nWould you like to read a specific commit? (y/n): "
            ).strip().lower()

            if answer == "y":
                read_commit()

        elif choice == "4":
            update_commit()

        elif choice == "5":
            delete_commit()

        elif choice == "6":
            most_active_contributors()

        elif choice == "7":
            most_active_repositories()

        elif choice == "8":
            contributor_collaboration()

        elif choice == "9":
            print("Exiting GitHub Archive Hub.")
            break

        else:
            print("Invalid choice. Please try again.")


# Run the application
if __name__ == "__main__":
    try:
        setup_database()
        main()

    except Exception as e:
        print(f"Application error: {e}")

    finally:
        driver.close()
        print("Database connection closed.")
