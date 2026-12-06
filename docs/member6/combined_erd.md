# Combined ER diagram (all six modules)

Prepared by Member 6 (Sanuth) as ERD editor, from the tables in `database/full_install.sql`. Drafted with AI assistance (Claude, Anthropic, 6 Dec 2026); checked by Member 6 against the implemented schema. The column-level diagram generated from the real database is in [database_diagram.md](database_diagram.md).

Crow's-foot notation. The symbol next to an entity says how many of **that** entity take part: `||` exactly one (total participation), `|o` zero or one (partial), `|{` one or many (total), `o{` zero or many (partial).

```mermaid
erDiagram
    FREELANCER ||--|| FREELANCER_PROFILE : "has"
    ORGANIZATION |o--o{ CLIENT : "employs"
    CLIENT ||--o{ PROJECT : "posts"
    AI_CATEGORY ||--o{ AI_SKILL : "groups"
    AI_CATEGORY ||--o{ AI_SERVICE : "groups"
    FREELANCER ||--o{ FREELANCER_SKILL : "lists"
    AI_SKILL ||--o{ FREELANCER_SKILL : "held in"
    FREELANCER ||--o{ FREELANCER_SERVICE : "offers"
    AI_SERVICE ||--o{ FREELANCER_SERVICE : "offered in"
    PROJECT ||--o{ PROJECT_REQUIREMENT : "requires"
    AI_SKILL |o--o{ PROJECT_REQUIREMENT : "needed skill"
    AI_SERVICE |o--o{ PROJECT_REQUIREMENT : "needed service"
    PROJECT ||--o{ PROPOSAL : "receives"
    FREELANCER ||--o{ PROPOSAL : "submits"
    PROJECT ||--o| PROJECT_ASSIGNMENT : "assigned through"
    PROPOSAL ||--o| PROJECT_ASSIGNMENT : "accepted as"
    FREELANCER ||--o{ PROJECT_ASSIGNMENT : "works on"
    PROJECT_ASSIGNMENT ||--o{ PAYMENT : "paid by"
    PROJECT_ASSIGNMENT ||--o{ REVIEW : "reviewed in"

    FREELANCER {
        int freelancer_id PK
        string email UK
        string first_name
        string last_name
        string account_status
    }
    FREELANCER_PROFILE {
        int profile_id PK
        int freelancer_id FK, UK
        string headline
        decimal hourly_rate
    }
    ORGANIZATION {
        int organization_id PK
        string organization_name UK
    }
    CLIENT {
        int client_id PK
        string email UK
        int organization_id FK
        string client_type
        string account_status
    }
    AI_CATEGORY {
        int category_id PK
        string category_name UK
    }
    AI_SKILL {
        int skill_id PK
        int category_id FK
        string skill_name UK
    }
    AI_SERVICE {
        int service_id PK
        int category_id FK
        string service_name UK
        decimal standard_rate
    }
    FREELANCER_SKILL {
        int freelancer_id PK, FK
        int skill_id PK, FK
        string proficiency_level
        int years_experience
    }
    FREELANCER_SERVICE {
        int freelancer_id PK, FK
        int service_id PK, FK
        decimal custom_rate
        int delivery_days
    }
    PROJECT {
        int project_id PK
        int client_id FK
        string title
        decimal budget
        string status
    }
    PROJECT_REQUIREMENT {
        int requirement_id PK
        int project_id FK
        int skill_id FK
        int service_id FK
    }
    PROPOSAL {
        int proposal_id PK
        int project_id FK
        int freelancer_id FK
        decimal proposed_amount
        string status
    }
    PROJECT_ASSIGNMENT {
        int assignment_id PK
        int project_id FK, UK
        int proposal_id FK, UK
        int freelancer_id FK
        decimal agreed_amount
        string assignment_status
        string payment_progress_status
    }
    PAYMENT {
        int payment_id PK
        int assignment_id FK
        decimal amount_paid
        string payment_status
    }
    REVIEW {
        int review_id PK
        int assignment_id FK
        string reviewer_type
        int rating
    }
    ADMIN {
        int admin_id PK
        string email UK
        string admin_role
        string account_status
    }
```

Only the key and most important attributes are drawn so the diagram stays readable at A4 width; every column is in [database_diagram.md](database_diagram.md) and in each member's data dictionary.

## Relationships, cardinality and participation

| Relationship | Cardinality | Participation | Implemented as |
|---|---|---|---|
| Freelancer has Freelancer_Profile | 1:1 | Total on both sides (every profile belongs to one freelancer; every sample freelancer has a profile) | `freelancer_profile.freelancer_id` FK + UNIQUE |
| Organization employs Client | 1:N | Partial on both sides (an individual client has no organization) | `client.organization_id` nullable FK |
| Client posts Project | 1:N | Project total, client partial | `Project.client_id` FK NOT NULL |
| AI_Category groups AI_Skill / AI_Service | 1:N | Skill/service total, category partial | `category_id` FK NOT NULL |
| Freelancer ↔ AI_Skill | M:N | Partial | junction `freelancer_skill` (composite PK) |
| Freelancer ↔ AI_Service | M:N | Partial | junction `freelancer_service` (composite PK) |
| Project requires skills/services | 1:N | Requirement total on project; skill or service optional per row | `Project_Requirement` with nullable `skill_id` / `service_id` FKs |
| Freelancer proposes on Project | M:N | Partial | `Proposal` (UNIQUE project_id + freelancer_id) |
| Project is assigned through one accepted Proposal | 1:1 | Assignment total, project/proposal partial | `Project_Assignment.project_id` and `proposal_id` FK + UNIQUE |
| Project_Assignment is paid by Payment | 1:N | Payment total, assignment partial | `Payment.assignment_id` FK NOT NULL |
| Project_Assignment is reviewed in Review | 1:N | Review total, assignment partial | `Review.assignment_id` FK NOT NULL; UNIQUE (assignment_id, reviewer_type) allows one client and one freelancer review per assignment |
| Admin monitors accounts | not stored | — | Admin changes `account_status` in `freelancer` and `client`; no FK, because monitoring is an action, not stored data |

## Assumptions behind the diagram

1. One active freelancer per project: a project has at most one assignment (UNIQUE `project_id`).
2. An assignment always comes from an accepted proposal (UNIQUE `proposal_id`).
3. Payments are recorded against the assignment, not the project, so partial payments can be tracked against the agreed amount.
4. Admin is a standalone entity; complaints/disputes are not implemented, so there is no Complaint entity.
