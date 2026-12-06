# Implemented database diagram

Generated on 6 Dec 2026 from the real `ai_freelance_platform` database (MySQL 8.0, loaded with `database/full_install.sql`) by reading `information_schema`: every table, column, primary key (PK), foreign key (FK) and unique key (UK) below exists in the implemented schema. GitHub renders this diagram on the file page.

Crow's-foot notation: `||` exactly one, `|o` zero or one, `o{` zero or many, `o|` zero or one on the child side (a unique FK).

```mermaid
erDiagram
    admin {
        int admin_id PK
        varchar full_name
        varchar email UK
        varchar password_hash
        varchar admin_role
        date created_date
        varchar account_status
    }
    ai_category {
        int category_id PK
        varchar category_name UK
        varchar description
        tinyint is_active
    }
    ai_service {
        int service_id PK
        varchar service_name UK
        int category_id FK
        varchar description
        decimal standard_rate
        tinyint is_active
        datetime created_at
    }
    ai_skill {
        int skill_id PK
        varchar skill_name UK
        int category_id FK
        varchar description
        tinyint is_active
        datetime created_at
    }
    client {
        int client_id PK
        varchar first_name
        varchar last_name
        varchar email UK
        varchar password_hash
        varchar phone
        varchar country
        varchar client_type
        int organization_id FK
        date registration_date
        varchar account_status
        varchar full_name
    }
    freelancer {
        int freelancer_id PK
        varchar first_name
        varchar last_name
        varchar full_name
        varchar email UK
        varchar password_hash
        varchar phone
        varchar country
        datetime registration_date
        varchar account_status
    }
    freelancer_profile {
        int profile_id PK
        int freelancer_id FK, UK
        varchar headline
        text biography
        int years_experience
        decimal hourly_rate
        text portfolio_details
        varchar availability_status
    }
    freelancer_service {
        int freelancer_id PK, FK
        int service_id PK, FK
        decimal custom_rate
        int delivery_days
        datetime added_at
    }
    freelancer_skill {
        int freelancer_id PK, FK
        int skill_id PK, FK
        varchar proficiency_level
        int years_experience
        datetime added_at
    }
    organization {
        int organization_id PK
        varchar organization_name UK
        varchar industry
        varchar website
        varchar country
        varchar contact_email
        date registration_date
    }
    Payment {
        int payment_id PK
        int assignment_id FK
        decimal amount_paid
        date payment_date
        varchar payment_status
        varchar payment_method
        varchar reference_no
    }
    Project {
        int project_id PK
        int client_id FK
        varchar title
        text description
        decimal budget
        date posted_date
        date deadline_date
        varchar status
    }
    Project_Assignment {
        int assignment_id PK
        int project_id FK, UK
        int freelancer_id FK
        int proposal_id FK, UK
        decimal agreed_amount
        date start_date
        date end_date
        varchar assignment_status
        enum payment_progress_status
    }
    Project_Requirement {
        int requirement_id PK
        int project_id FK
        int skill_id FK
        int service_id FK
        varchar minimum_level
        varchar notes
    }
    Proposal {
        int proposal_id PK
        int project_id FK
        int freelancer_id FK
        text cover_letter
        decimal proposed_amount
        int estimated_days
        date submitted_date
        varchar status
    }
    Review {
        int review_id PK
        int assignment_id FK
        varchar reviewer_type
        int rating
        text comment_text
        date review_date
    }
    ai_category ||--o{ ai_service : "category_id"
    ai_category ||--o{ ai_skill : "category_id"
    organization |o--o{ client : "organization_id"
    freelancer ||--o| freelancer_profile : "freelancer_id"
    freelancer ||--o{ freelancer_service : "freelancer_id"
    ai_service ||--o{ freelancer_service : "service_id"
    freelancer ||--o{ freelancer_skill : "freelancer_id"
    ai_skill ||--o{ freelancer_skill : "skill_id"
    Project_Assignment ||--o{ Payment : "assignment_id"
    client ||--o{ Project : "client_id"
    freelancer ||--o{ Project_Assignment : "freelancer_id"
    Project ||--o| Project_Assignment : "project_id"
    Proposal ||--o| Project_Assignment : "proposal_id"
    Project ||--o{ Project_Requirement : "project_id"
    ai_service |o--o{ Project_Requirement : "service_id"
    ai_skill |o--o{ Project_Requirement : "skill_id"
    freelancer ||--o{ Proposal : "freelancer_id"
    Project ||--o{ Proposal : "project_id"
    Project_Assignment ||--o{ Review : "assignment_id"
```
