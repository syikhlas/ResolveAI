# ResolveAI

A support agent opens a ticket, checks the company's policy and approves a reply.
This first milestone implements the ticket queue. The planned AI assistant will
retrieve relevant policy passages and draft a reply with citations for agent review.

## Run locally on Windows

Install Python 3.12. Open PowerShell in the repository root.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --reload
```

On Linux or macOS use python3.12 to create the environment and .venv/bin/python for the remaining commands.

Visit [Swagger UI](http://127.0.0.1:8000/docs). Expand POST /tickets, select Try it out, paste this example and click Execute.

```json
{
  "subject": "Laptop return",
  "description": "I bought a laptop 20 days ago. Can I return it?",
  "status": "open"
}
```

Expect HTTP 201 and a new ID. Use GET /tickets to see the queue. Use the ID with
GET, PUT or DELETE /tickets/{ticket_id}. PUT replaces the entire ticket.
Valid statuses are open, in_progress and closed. GET /health checks process availability.

SQLite stores tickets in resolveai.db in the working directory. Tests use temporary databases.
Use synthetic tickets locally. The API has no authentication yet.

## Development

Create a branch for each change, run the tests and open a pull request to main.
GitHub Actions runs the same tests on pushes and pull requests.

## Next milestones

1. Add PostgreSQL migrations, authentication and organization access controls.
2. Ingest policy documents, retrieve passages with pgvector and evaluate cited answers.
3. Cache repeated lookups in Redis with organization isolation and document versioning.
4. Package with Docker and deploy a staging demo.
