# GitHub Archive Hub - Neo4j Integration

## Application Description

GitHub Archive Hub is a Python application that integrates
Neo4j to import, manage, and analyze GitHub Archive data.
The application uses a graph database to establish
relationships between contributors, commits, and repositories.

Users can import JSON data, perform CRUD operations, view
commit records, and analyze contributor activity, repository
activity, and contributor collaboration through an interactive
menu.

## Group Members

- Lastazia Dickens
- Jonathan Haynes

## Technologies Used

- Python 3.11
- Neo4j Community Edition
- Neo4j Desktop
- Neo4j Python Driver
- Cypher Query Language
- JSON
- Python IDLE
- GitHub Desktop
- GitHub

## Installation and Setup

1. Install Python 3.
2. Install Neo4j Desktop.
3. Create a local Neo4j instance named GitHubArchiveHub.
4. Configure the instance using the authentication credentials
   established in the Guided Practice.
5. Start the Neo4j instance.
6. Install the Neo4j Python driver using the following command:

   ```bash
   pip install neo4j
   ```

7. Clone or download this GitHub repository.
8. Place the provided Commits.json dataset in the project folder.

## Database Connection

The application uses the following local connection settings:

- URI: bolt://127.0.0.1:7687
- Database: neo4j

The application prompts users to enter their Neo4j username
and password at startup. Authentication credentials are not
hardcoded into the Python application.

Database constraints and indexes are automatically created
when the application starts.

## Graph Database Structure

The application uses three types of nodes:

### Contributor

- name
- email

### Commit

- id
- commit_hash
- message
- raw_data (for imported records)

### Repository

- name

### Relationships

- AUTHORED: Connects contributors to their commits.
- BELONGS_TO: Connects commits to their repositories.

The graph structure allows the application to analyze
relationships between contributors, commits, and repositories.

## Application Features

### JSON Data Import

Imports GitHub Archive commit records from a line-delimited
JSON file. Records are imported in batches of 100 to improve
memory management. Each commit receives a unique ID.

The application successfully imported 25,000 commit records.

### CRUD Operations

- Create: Add new commit records and their relationships.
- Read: View sample records, display the total record count,
  and retrieve individual commits using their unique IDs.
- Update: Modify existing commit messages.
- Delete: Remove commit records and their associated
  relationships after user confirmation.

### Feature 1 - Most Active Contributors

Displays the top 10 contributors ranked by their total
number of commits using the AUTHORED relationship.

### Feature 2 - Most Active Repositories

Displays the top 10 repositories ranked by their total
number of commits using the BELONGS_TO relationship.

### Feature 3 - Contributor Collaboration

Identifies pairs of contributors who have commits associated
with the same repositories. Contributors are ranked by the
number of distinct repositories they share.

Shared repositories indicate potential collaboration rather
than confirmed direct teamwork. Repository forks and shared
commit histories may influence the results.

## Running the Application

1. Ensure the Neo4j instance is running.
2. Open neo4j_app.py using Python IDLE or another Python editor.
3. Run the application.
4. Enter the Neo4j username and password.
5. Select an option from the interactive menu.

The application can also be launched from the command line:

```bash
python neo4j_app.py
```

## Application Menu

1. Import JSON Data
2. Create Commit
3. View and Read Commits
4. Update Commit
5. Delete Commit
6. Most Active Contributors
7. Most Active Repositories
8. Contributor Collaboration
9. Exit

## Dataset Information

The application uses the provided GitHub Archive Commits.json
dataset containing 25,000 commit records.

The dataset is excluded from the GitHub repository using
the .gitignore file. Users must obtain a copy of the dataset
before importing records.

The import function accepts either a filename located in
the project folder or a complete file path.

Importing the same dataset multiple times will create
additional commit records.

## Performance and Error Handling

The application includes:

- Batch importing to manage memory usage.
- Contributor indexing to improve lookup performance.
- Unique constraints for commit IDs and repository names.
- Parameterized Cypher queries.
- Error handling for database operations.
- Invalid menu selection handling.
- Missing file and invalid JSON handling.
- Confirmation before deleting commit records.
- Shortened commit previews with full message retrieval.
- Proper database connection closure.

## Application Testing

The application was tested to verify:

- Successful database connection and authentication.
- Successful import of 25,000 commit records.
- All four CRUD operations.
- Record counting and sample record viewing.
- Execution of all three analytical features.
- Invalid menu selections and missing file handling.
- Successful application exit and connection closure.

Contributor and repository activity results were consistent
with the previous MongoDB and Cassandra implementations.
The contributor collaboration feature executed successfully,
although its shared repository counts have not been
independently verified.
