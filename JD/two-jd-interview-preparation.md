# Interview preparation for the two JDs

The two positions share Python backend development, PostgreSQL, REST integration, security, Git, troubleshooting and production delivery. One specializes in agentic AI and the other in mobile development. Study the common backend material first, then rehearse the appropriate project.

## Shared study list

| Priority | Topic | Revision file |
| --- | --- | --- |
| High | Python async, concurrency, FastAPI, REST, Pydantic, auth and testing | [FastAPI](../Python/000-last-moment/python-notes/11-fastapi-question-and-answer.md) · [Concurrency](../Python/000-last-moment/python-notes/08-async-concurrency-question-and-answer.md) |
| High | PostgreSQL joins, indexes, query plans, transactions, schema and migrations | [Optimization](../Mysql-Pgsql/000-last-moment/sql-practice/06-query-optimization-question-and-answer.md) · [PostgreSQL](../Mysql-Pgsql/000-last-moment/sql-practice/10-postgresql-specific-question-and-answer.md) · [Corrected procedure exercise](../Mysql-Pgsql/000-last-moment/sql-practice/09-stored-procedures-question-and-answer.md) |
| High | Authentication, authorization and request safety | [Authentication](../Security-Web-server-App./000-last-moment/security-notes/06-authentication-question-and-answer.md) · [API security](../Security-Web-server-App./000-last-moment/security-notes/14-api-security-question-and-answer.md) |
| High | Linux, Docker, monitoring, CI/CD, Git | [Linux commands](../Embaded-Linux/08-linux-command-lab/notes.md) · [Git](../Docker-Cicd-Github/000-last-moment/devops-notes/02-git-github-question-and-answer.md) · [Monitoring](../Docker-Cicd-Github/000-last-moment/devops-notes/18-monitoring-question-and-answer.md) |
| Medium | AWS compute, database, storage, and rollouts | [Compute](../cloud-aws-azore/000-last-moment/cloud-notes/04-aws-compute-question-and-answer.md) · [RDS](../cloud-aws-azore/000-last-moment/cloud-notes/03-aws-databases-question-and-answer.md) |
| Medium | Production debugging and collaboration | [Troubleshooting](../SystemDesign/11-Interview-Playbook/16-production-troubleshooting-for-both-jds.md) · [Agile/Scrum](../SystemDesign/11-Interview-Playbook/15-agile-scrum-and-production-collaboration.md) |

## JD 1 · Python and agentic AI

1. Rehearse [LangChain v1 and MCP](../Ai-engineer/ai-engineer-notes/08-langchain/langchain-v1-agents-middleware.md), [MCP Q&A](../Ai-engineer/000-last-moment/ai-engineer-notes/Generative-Ai/01-mcp-question-and-answer.md), and [LangGraph](../Ai-engineer/000-last-moment/ai-engineer-notes/11-langgraph-question-and-answer.md).
2. Review [RAG](../Ai-engineer/000-last-moment/ai-engineer-notes/07-rag-pipeline-question-and-answer.md), [vector databases](../Ai-engineer/000-last-moment/ai-engineer-notes/05-vector-databases-question-and-answer.md), and [streaming React UI](../SystemDesign/10-AI-Engineering/154-Streaming-Responses.md).
3. Study the [three complete project walkthroughs](../Ai-engineer/project-scenarios/ai-projects-notes/README.md) and [75 project questions](../Ai-engineer/000-last-moment/ai-engineer-notes/project-scenarios-question-and-answer.md).

## JD 2 · React Native with Python and PostgreSQL

1. Review [current RN architecture milestones](../React-native/000-last-moment/14-versions-and-platform-choices-question-and-answer.md), [navigation](../React-native/000-last-moment/04-navigation-question-and-answer.md), [state management](../React-native/000-last-moment/05-hooks-state-question-and-answer.md), [networking](../React-native/000-last-moment/07b-networking-question-and-answer.md) and [performance](../React-native/000-last-moment/08-performance-question-and-answer.md).
2. Rehearse [mobile design handoff](../React-native/03-styling/mobile-ui-ux-design-handoff.md), [MobX](../React-native/05-hooks-state/mobx-and-state-selection.md), [Django/Flask](../Python/python-notes/11-fastapi/django-rest-framework-and-flask.md) and [mobile authentication](../SystemDesign/08-Mobile-System-Design/M16-Mobile-Auth-Token-Refresh-Biometric.md).
3. Study the [complete field-checklist project](../React-native/project-scenarios/mobile-projects-notes/project-a-field-checklist/README.md), [25 project questions](../React-native/000-last-moment/project-scenarios-question-and-answer.md), and Android/iOS publishing and OTA topics in the mobile revision folder.

## Five-year experience rehearsal

Prepare examples from your own work on project ownership, architectural decisions, difficult production incidents, code reviews, stakeholder disagreements and measurable outcomes. Use the repository's fictional projects for practice and present local fixture measurements as such. [Project story practice](../SystemDesign/11-Interview-Playbook/13-Consulting-Interview-Practice.md)
