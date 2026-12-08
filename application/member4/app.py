"""
app.py – Flask application for Member 4: Project Lifecycle.
Routes for posting projects, managing requirements, browsing, proposals,
freelancer selection, and status tracking.

TEMPORARY LOGIN: Uses an "Act as" dropdown instead of real authentication.
This must be replaced when Members 1 and 2 provide the real login system.
"""

import os
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, abort
)
from dotenv import load_dotenv
import mysql.connector

import db

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
load_dotenv()  # Load .env file

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-fallback-key")


# ---------------------------------------------------------------------------
# Template context: inject current user info into every template
# ---------------------------------------------------------------------------
@app.context_processor
def inject_user():
    """Make session user data available in all templates."""
    return {
        "current_user_id": session.get("user_id"),
        "current_user_name": session.get("user_name"),
        "current_role": session.get("role"),
    }


# ---------------------------------------------------------------------------
# TEMPORARY LOGIN – "Act as" selector
# This is a placeholder. Replace with real authentication from Members 1 & 2.
# ---------------------------------------------------------------------------

@app.route("/switch-user", methods=["GET", "POST"])
def switch_user():
    """
    TEMPORARY: Show a form to pick a user to act as.
    Lists all Clients and Freelancers (Active and Suspended).
    Stores role and id in the Flask session.
    """
    if request.method == "POST":
        user_type = request.form.get("user_type")  # 'client' or 'freelancer'
        user_id = request.form.get("user_id")

        if user_type == "client" and user_id:
            # Fetch client name from database
            row = db.query(
                "SELECT CONCAT(first_name, ' ', last_name) AS full_name, account_status FROM client WHERE client_id = %s",
                (user_id,), fetchone=True
            )
            if row:
                session["role"] = "client"
                session["user_id"] = int(user_id)
                session["user_name"] = row["full_name"]
                session["account_status"] = row["account_status"]
                flash(f"Now acting as Client: {row['full_name']}", "success")
                return redirect(url_for("my_projects"))

        elif user_type == "freelancer" and user_id:
            # Fetch freelancer name from database
            row = db.query(
                "SELECT full_name, account_status FROM freelancer WHERE freelancer_id = %s",
                (user_id,), fetchone=True
            )
            if row:
                session["role"] = "freelancer"
                session["user_id"] = int(user_id)
                session["user_name"] = row["full_name"]
                session["account_status"] = row["account_status"]
                flash(f"Now acting as Freelancer: {row['full_name']}", "success")
                return redirect(url_for("browse_projects"))

        flash("Please select a valid user.", "error")
        return redirect(url_for("switch_user"))

    # GET – load all clients and freelancers for the dropdowns
    clients = db.query(
        "SELECT client_id, CONCAT(first_name, ' ', last_name) AS full_name, account_status FROM client ORDER BY first_name, last_name",
        fetchall=True
    )
    freelancers = db.query(
        "SELECT freelancer_id, full_name, account_status FROM freelancer ORDER BY full_name",
        fetchall=True
    )
    return render_template("switch_user.html", clients=clients, freelancers=freelancers)


@app.route("/logout")
def logout():
    """Clear the session (temporary login)."""
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("switch_user"))


# ---------------------------------------------------------------------------
# Helper: require login
# ---------------------------------------------------------------------------
def require_login():
    """Return True if user is logged in, otherwise redirect."""
    if "user_id" not in session:
        flash("Please select a user first.", "warning")
        return False
    return True


def require_role(role):
    """Check the user is logged in with a specific role."""
    if not require_login():
        return False
    if session.get("role") != role:
        return False
    return True


# ---------------------------------------------------------------------------
# Home page – redirect based on role
# ---------------------------------------------------------------------------

@app.before_request
def normalise_login_session():
    """The group login may store the role as 'Client'/'Freelancer'; this app expects lower case."""
    if session.get("role"):
        session["role"] = str(session["role"]).strip().lower()


@app.route("/")
def index():
    """Redirect to the appropriate landing page based on role."""
    if "user_id" not in session:
        return redirect(url_for("switch_user"))
    if session.get("role") == "client":
        return redirect(url_for("my_projects"))
    return redirect(url_for("browse_projects"))


# ===========================================================================
# SCREEN 1: Post project (client) + My projects list
# ===========================================================================

@app.route("/projects/new", methods=["GET", "POST"])
def post_project():
    """
    Client form to create a new project.
    Calls the stored procedure sp_create_project.
    """
    if not require_role("client"):
        return redirect(url_for("switch_user"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        budget_str = request.form.get("budget", "").strip()
        deadline_str = request.form.get("deadline", "").strip()

        # --- Client-side validation ---
        errors = {}
        if not title:
            errors["title"] = "Title is required."
        if not description:
            errors["description"] = "Description is required."

        budget = None
        if not budget_str:
            errors["budget"] = "Budget is required."
        else:
            try:
                budget = Decimal(budget_str)
                if budget <= 0:
                    errors["budget"] = "Budget must be greater than 0."
            except InvalidOperation:
                errors["budget"] = "Budget must be a valid number."

        deadline = None
        if not deadline_str:
            errors["deadline"] = "Deadline is required."
        else:
            try:
                deadline = datetime.strptime(deadline_str, "%Y-%m-%d").date()
                if deadline < date.today():
                    errors["deadline"] = "Deadline cannot be in the past."
            except ValueError:
                errors["deadline"] = "Invalid date format."

        if errors:
            return render_template("post_project.html", errors=errors,
                                   form=request.form)

        # --- Call stored procedure ---
        try:
            new_id = db.call_procedure("sp_create_project", (
                session["user_id"], title, description, float(budget), deadline_str
            ))
            flash("Project created successfully!", "success")
            return redirect(url_for("requirements_editor", project_id=new_id))
        except mysql.connector.Error as e:
            if e.errno == 1644:
                flash(e.msg, "error")
            else:
                flash(f"Database error: {e.msg}", "error")
            return render_template("post_project.html", errors={},
                                   form=request.form)

    return render_template("post_project.html", errors={}, form={})


@app.route("/projects/mine")
def my_projects():
    """
    List all projects owned by the current client.
    Shows status, requirement count, and proposal count.
    """
    if not require_role("client"):
        return redirect(url_for("switch_user"))

    # Fetch client's projects with aggregated counts
    projects = db.query("""
        SELECT p.project_id, p.title, p.status, p.budget, p.deadline_date,
               p.posted_date,
               (SELECT COUNT(*) FROM Project_Requirement r
                WHERE r.project_id = p.project_id) AS req_count,
               (SELECT COUNT(*) FROM Proposal pr
                WHERE pr.project_id = p.project_id) AS prop_count
        FROM Project p
        WHERE p.client_id = %s
        ORDER BY p.posted_date DESC
    """, (session["user_id"],), fetchall=True)

    return render_template("my_projects.html", projects=projects)


# ===========================================================================
# SCREEN 2: Requirements editor (client who owns the project)
# ===========================================================================

@app.route("/projects/<int:project_id>/requirements", methods=["GET", "POST"])
def requirements_editor(project_id):
    """
    List, add, and delete requirements for a project.
    Only the owning client can access this page.
    """
    if not require_role("client"):
        return redirect(url_for("switch_user"))

    # Verify project exists and belongs to this client
    project = db.query(
        "SELECT * FROM Project WHERE project_id = %s", (project_id,), fetchone=True
    )
    if not project:
        abort(404)
    if project["client_id"] != session["user_id"]:
        flash("You are not allowed to edit this project's requirements.", "error")
        return render_template("not_allowed.html"), 403

    if request.method == "POST":
        action = request.form.get("action")

        if action == "add":
            skill_id = request.form.get("skill_id") or None
            service_id = request.form.get("service_id") or None
            minimum_level = request.form.get("minimum_level", "").strip() or None
            notes = request.form.get("notes", "").strip() or None

            # At least one of skill or service is required
            if not skill_id and not service_id:
                flash("At least one of Skill or Service is required.", "error")
            elif (skill_id and not db.query(
                    "SELECT 1 FROM ai_skill WHERE skill_id = %s AND is_active = 1",
                    (skill_id,), fetchone=True)) or (service_id and not db.query(
                    "SELECT 1 FROM ai_service WHERE service_id = %s AND is_active = 1",
                    (service_id,), fetchone=True)):
                # Deactivated (or unknown) catalogue entries cannot be added to a project
                flash("That skill or service is no longer available.", "error")
            else:
                try:
                    # Insert new requirement
                    db.execute("""
                        INSERT INTO Project_Requirement
                            (project_id, skill_id, service_id, minimum_level, notes)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (project_id, skill_id, service_id, minimum_level, notes))
                    flash("Requirement added.", "success")
                except mysql.connector.Error as e:
                    if e.errno == 1644:
                        flash(e.msg, "error")
                    else:
                        flash(f"Database error: {e.msg}", "error")

        elif action == "edit":
            # Edit an existing requirement (only if it belongs to this project)
            req_id = request.form.get("requirement_id")
            skill_id = request.form.get("skill_id") or None
            service_id = request.form.get("service_id") or None
            minimum_level = request.form.get("minimum_level", "").strip() or None
            notes = request.form.get("notes", "").strip() or None
            current = db.query(
                "SELECT skill_id, service_id FROM Project_Requirement "
                "WHERE requirement_id = %s AND project_id = %s",
                (req_id, project_id), fetchone=True)
            if not current:
                flash("Requirement not found.", "error")
            elif not skill_id and not service_id:
                flash("At least one of Skill or Service is required.", "error")
            elif (skill_id and str(skill_id) != str(current["skill_id"]) and not db.query(
                    "SELECT 1 FROM ai_skill WHERE skill_id = %s AND is_active = 1",
                    (skill_id,), fetchone=True)) or (service_id and str(service_id) != str(current["service_id"]) and not db.query(
                    "SELECT 1 FROM ai_service WHERE service_id = %s AND is_active = 1",
                    (service_id,), fetchone=True)):
                # A changed skill/service must be active (an unchanged one is left as it was)
                flash("That skill or service is no longer available.", "error")
            else:
                try:
                    db.execute("""
                        UPDATE Project_Requirement
                        SET skill_id = %s, service_id = %s, minimum_level = %s, notes = %s
                        WHERE requirement_id = %s AND project_id = %s
                    """, (skill_id, service_id, minimum_level, notes, req_id, project_id))
                    flash("Requirement updated.", "success")
                except mysql.connector.Error as e:
                    flash(f"Could not update requirement: {e.msg}", "error")

        elif action == "delete":
            req_id = request.form.get("requirement_id")
            if req_id:
                try:
                    # Delete requirement (only if it belongs to this project)
                    db.execute("""
                        DELETE FROM Project_Requirement
                        WHERE requirement_id = %s AND project_id = %s
                    """, (req_id, project_id))
                    flash("Requirement removed.", "success")
                except mysql.connector.Error as e:
                    flash(f"Could not delete requirement: {e.msg}", "error")

        return redirect(url_for("requirements_editor", project_id=project_id))

    # GET: Load existing requirements, skills, and services
    requirements = db.query("""
        SELECT r.requirement_id, r.minimum_level, r.notes,
               s.skill_name, sv.service_name
        FROM Project_Requirement r
        LEFT JOIN ai_skill s ON r.skill_id = s.skill_id
        LEFT JOIN ai_service sv ON r.service_id = sv.service_id
        WHERE r.project_id = %s
        ORDER BY r.requirement_id
    """, (project_id,), fetchall=True)

    # Load skill and service dropdowns
    skills = db.query("SELECT skill_id, skill_name FROM ai_skill WHERE is_active = 1 ORDER BY skill_name", fetchall=True)
    services = db.query("SELECT service_id, service_name FROM ai_service WHERE is_active = 1 ORDER BY service_name", fetchall=True)

    # ?edit=<id> shows the form pre-filled so the requirement can be changed
    editing = None
    edit_id = request.args.get("edit")
    if edit_id:
        editing = db.query(
            "SELECT requirement_id, skill_id, service_id, minimum_level, notes "
            "FROM Project_Requirement WHERE requirement_id = %s AND project_id = %s",
            (edit_id, project_id), fetchone=True)

    return render_template("requirements_editor.html",
                           project=project, requirements=requirements,
                           skills=skills, services=services, editing=editing)


# ===========================================================================
# SCREEN 3: Browse projects (freelancer, also visible to all)
# ===========================================================================

@app.route("/projects/browse")
def browse_projects():
    """
    List only Open projects with filters: keyword, skill, service,
    min/max budget. Sorting by newest or budget.
    """
    if not require_login():
        return redirect(url_for("switch_user"))

    # Read filter parameters
    keyword = request.args.get("keyword", "").strip()
    skill_id = request.args.get("skill_id", "")
    service_id = request.args.get("service_id", "")
    min_budget = request.args.get("min_budget", "")
    max_budget = request.args.get("max_budget", "")
    sort_by = request.args.get("sort", "newest")

    # Build query dynamically with parameterised placeholders
    sql = """
        SELECT DISTINCT p.project_id, p.title, p.budget, p.deadline_date,
               p.posted_date,
               (SELECT COUNT(*) FROM Proposal pr WHERE pr.project_id = p.project_id) AS prop_count,
               (SELECT COUNT(*) FROM Project_Requirement r WHERE r.project_id = p.project_id) AS req_count
        FROM Project p
        LEFT JOIN Project_Requirement r ON p.project_id = r.project_id
    """
    where_clauses = ["p.status = 'Open'"]
    params = []

    if keyword:
        where_clauses.append("p.title LIKE %s")
        params.append(f"%{keyword}%")

    if skill_id:
        where_clauses.append("r.skill_id = %s")
        params.append(int(skill_id))

    if service_id:
        where_clauses.append("r.service_id = %s")
        params.append(int(service_id))

    if min_budget:
        try:
            where_clauses.append("p.budget >= %s")
            params.append(float(min_budget))
        except ValueError:
            pass

    if max_budget:
        try:
            where_clauses.append("p.budget <= %s")
            params.append(float(max_budget))
        except ValueError:
            pass

    sql += " WHERE " + " AND ".join(where_clauses)

    if sort_by == "budget_asc":
        sql += " ORDER BY p.budget ASC"
    elif sort_by == "budget_desc":
        sql += " ORDER BY p.budget DESC"
    else:
        sql += " ORDER BY p.posted_date DESC"

    projects = db.query(sql, tuple(params), fetchall=True)

    # Load skill and service lists for filter dropdowns
    skills = db.query("SELECT skill_id, skill_name FROM ai_skill WHERE is_active = 1 ORDER BY skill_name", fetchall=True)
    services = db.query("SELECT service_id, service_name FROM ai_service WHERE is_active = 1 ORDER BY service_name", fetchall=True)

    return render_template("browse_projects.html", projects=projects,
                           skills=skills, services=services, filters=request.args)


@app.route("/projects/<int:project_id>")
def project_detail(project_id):
    """
    Show project details: description, budget, deadline, requirements.
    Freelancers see a "Submit proposal" button.
    """
    if not require_login():
        return redirect(url_for("switch_user"))

    # Fetch project
    project = db.query(
        "SELECT p.*, CONCAT(c.first_name, ' ', c.last_name) AS client_name FROM Project p JOIN client c ON p.client_id = c.client_id WHERE p.project_id = %s",
        (project_id,), fetchone=True
    )
    if not project:
        abort(404)

    # Fetch requirements with skill/service names
    requirements = db.query("""
        SELECT r.*, s.skill_name, sv.service_name
        FROM Project_Requirement r
        LEFT JOIN ai_skill s ON r.skill_id = s.skill_id
        LEFT JOIN ai_service sv ON r.service_id = sv.service_id
        WHERE r.project_id = %s
        ORDER BY r.requirement_id
    """, (project_id,), fetchall=True)

    # Check if current freelancer already submitted a proposal
    already_proposed = False
    if session.get("role") == "freelancer":
        existing = db.query(
            "SELECT proposal_id FROM Proposal WHERE project_id = %s AND freelancer_id = %s",
            (project_id, session["user_id"]), fetchone=True
        )
        already_proposed = existing is not None

    return render_template("project_detail.html", project=project,
                           requirements=requirements,
                           already_proposed=already_proposed)


# ===========================================================================
# SCREEN 4: Submit proposal (freelancer)
# ===========================================================================

@app.route("/projects/<int:project_id>/propose", methods=["GET", "POST"])
def submit_proposal(project_id):
    """
    Freelancer submits a proposal: cover letter, proposed_amount, estimated_days.
    INSERT into Proposal table.
    """
    if not require_role("freelancer"):
        flash("Only freelancers can submit proposals.", "error")
        return render_template("not_allowed.html"), 403

    # Verify project exists
    project = db.query(
        "SELECT * FROM Project WHERE project_id = %s", (project_id,), fetchone=True
    )
    if not project:
        abort(404)

    if request.method == "POST":
        cover_letter = request.form.get("cover_letter", "").strip()
        amount_str = request.form.get("proposed_amount", "").strip()
        days_str = request.form.get("estimated_days", "").strip()

        # --- Validation ---
        errors = {}
        if not cover_letter:
            errors["cover_letter"] = "Cover letter is required."

        proposed_amount = None
        if not amount_str:
            errors["proposed_amount"] = "Proposed amount is required."
        else:
            try:
                proposed_amount = Decimal(amount_str)
                if proposed_amount <= 0:
                    errors["proposed_amount"] = "Amount must be greater than 0."
            except InvalidOperation:
                errors["proposed_amount"] = "Amount must be a valid number."

        estimated_days = None
        if not days_str:
            errors["estimated_days"] = "Estimated days is required."
        else:
            try:
                estimated_days = int(days_str)
                if estimated_days <= 0:
                    errors["estimated_days"] = "Days must be greater than 0."
            except ValueError:
                errors["estimated_days"] = "Days must be a whole number."

        if errors:
            return render_template("submit_proposal.html", project=project,
                                   errors=errors, form=request.form)

        # --- Insert proposal ---
        try:
            db.execute("""
                INSERT INTO Proposal (project_id, freelancer_id, cover_letter,
                                      proposed_amount, estimated_days)
                VALUES (%s, %s, %s, %s, %s)
            """, (project_id, session["user_id"], cover_letter,
                  float(proposed_amount), estimated_days))
            flash("Proposal submitted successfully!", "success")
            return redirect(url_for("project_detail", project_id=project_id))

        except mysql.connector.Error as e:
            if e.errno == 1062:
                # Duplicate key – unique constraint on (project_id, freelancer_id)
                flash("You have already submitted a proposal for this project.", "error")
            elif e.errno == 1644:
                # SIGNAL from trigger (e.g. project not Open, freelancer suspended)
                flash(e.msg, "error")
            elif "CONSTRAINT" in str(e.msg).upper() or "CHECK" in str(e.msg).upper():
                flash("Invalid input: please check your values.", "error")
            else:
                flash(f"Database error: {e.msg}", "error")
            return render_template("submit_proposal.html", project=project,
                                   errors={}, form=request.form)

    return render_template("submit_proposal.html", project=project,
                           errors={}, form={})


# ===========================================================================
# SCREEN 5: Review proposals (client owner)
# ===========================================================================

@app.route("/projects/<int:project_id>/proposals")
def review_proposals(project_id):
    """
    Client views all proposals for their project.
    Shows freelancer name, amount, days, cover letter, status, submitted date.
    Has a "Select this freelancer" link for Pending proposals.
    """
    if not require_role("client"):
        return redirect(url_for("switch_user"))

    # Verify project exists and belongs to this client
    project = db.query(
        "SELECT * FROM Project WHERE project_id = %s", (project_id,), fetchone=True
    )
    if not project:
        abort(404)
    if project["client_id"] != session["user_id"]:
        flash("You are not allowed to view proposals for this project.", "error")
        return render_template("not_allowed.html"), 403

    # Fetch all proposals with freelancer names
    proposals = db.query("""
        SELECT pr.*, f.full_name AS freelancer_name
        FROM Proposal pr
        JOIN freelancer f ON pr.freelancer_id = f.freelancer_id
        WHERE pr.project_id = %s
        ORDER BY pr.submitted_date DESC
    """, (project_id,), fetchall=True)

    return render_template("review_proposals.html", project=project,
                           proposals=proposals)


@app.route("/projects/<int:project_id>/proposals/<int:proposal_id>/select", methods=["GET", "POST"])
def select_freelancer(project_id, proposal_id):
    """
    Client selects a freelancer for the project.
    Shows a form with agreed_amount (defaults to proposed_amount), start_date, end_date.
    On submit: validates, then INSERT into Project_Assignment in a transaction.
    Trigger 1 handles setting Project to Assigned, proposal to Accepted, others to Rejected.
    """
    if not require_role("client"):
        return redirect(url_for("switch_user"))

    # Verify project exists and belongs to this client
    project = db.query(
        "SELECT * FROM Project WHERE project_id = %s", (project_id,), fetchone=True
    )
    if not project:
        abort(404)
    if project["client_id"] != session["user_id"]:
        flash("You are not allowed to select a freelancer for this project.", "error")
        return render_template("not_allowed.html"), 403

    # Verify proposal exists, belongs to this project, and is Pending
    proposal = db.query("""
        SELECT pr.*, f.full_name AS freelancer_name
        FROM Proposal pr
        JOIN freelancer f ON pr.freelancer_id = f.freelancer_id
        WHERE pr.proposal_id = %s AND pr.project_id = %s
    """, (proposal_id, project_id), fetchone=True)
    if not proposal:
        abort(404)

    if request.method == "POST":
        agreed_str = request.form.get("agreed_amount", "").strip()
        start_str = request.form.get("start_date", "").strip()
        end_str = request.form.get("end_date", "").strip()

        # --- Python-side validation BEFORE the insert ---
        errors = {}

        # 1. Project status must be Open
        if project["status"] != "Open":
            flash("This project is no longer Open. Cannot select a freelancer.", "error")
            return redirect(url_for("review_proposals", project_id=project_id))

        # 2. Proposal must be Pending
        if proposal["status"] != "Pending":
            flash("This proposal is no longer Pending.", "error")
            return redirect(url_for("review_proposals", project_id=project_id))

        # 3. Agreed amount > 0
        agreed_amount = None
        if not agreed_str:
            errors["agreed_amount"] = "Agreed amount is required."
        else:
            try:
                agreed_amount = Decimal(agreed_str)
                if agreed_amount <= 0:
                    errors["agreed_amount"] = "Agreed amount must be greater than 0."
            except InvalidOperation:
                errors["agreed_amount"] = "Must be a valid number."

        # 4. Dates
        start_date = None
        end_date = None
        if not start_str:
            errors["start_date"] = "Start date is required."
        else:
            try:
                start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
            except ValueError:
                errors["start_date"] = "Invalid date format."

        if not end_str:
            errors["end_date"] = "End date is required."
        else:
            try:
                end_date = datetime.strptime(end_str, "%Y-%m-%d").date()
            except ValueError:
                errors["end_date"] = "Invalid date format."

        # 5. end_date >= start_date
        if start_date and end_date and end_date < start_date:
            errors["end_date"] = "End date must be on or after start date."

        if errors:
            return render_template("select_freelancer.html", project=project,
                                   proposal=proposal, errors=errors,
                                   form=request.form)

        # 6. freelancer_id comes from the PROPOSAL, not from the form
        freelancer_id = proposal["freelancer_id"]

        # --- SELECTION TRANSACTION ---
        # Insert into Project_Assignment. Trigger 1 automatically:
        #   - Sets Project.status to 'Assigned'
        #   - Sets the chosen Proposal.status to 'Accepted'
        #   - Sets other Pending proposals to 'Rejected'
        # We do NOT repeat those updates in Python.
        try:
            db.execute_transaction([
                ("""
                    INSERT INTO Project_Assignment
                        (project_id, freelancer_id, proposal_id,
                         agreed_amount, start_date, end_date)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (project_id, freelancer_id, proposal_id,
                      float(agreed_amount), start_str, end_str))
            ])
            flash("Freelancer selected successfully! Project is now Assigned.", "success")
            return redirect(url_for("project_status", project_id=project_id))

        except mysql.connector.Error as e:
            if e.errno == 1644:
                flash(e.msg, "error")
            elif e.errno == 1062:
                flash("A freelancer has already been assigned to this project.", "error")
            else:
                flash(f"Database error: {e.msg}", "error")
            return render_template("select_freelancer.html", project=project,
                                   proposal=proposal, errors={},
                                   form=request.form)

    return render_template("select_freelancer.html", project=project,
                           proposal=proposal, errors={}, form={})


# ===========================================================================
# SCREEN 6: Status tracking
# ===========================================================================

@app.route("/projects/<int:project_id>/status", methods=["GET", "POST"])
def project_status(project_id):
    """
    Shows the project status timeline, assignment record, and buttons
    for allowed next states.
    When a project becomes Completed or Cancelled, also updates
    Project_Assignment.assignment_status in the same transaction.
    """
    if not require_login():
        return redirect(url_for("switch_user"))

    # Fetch project with client name
    project = db.query("""
        SELECT p.*, CONCAT(c.first_name, ' ', c.last_name) AS client_name
        FROM Project p JOIN client c ON p.client_id = c.client_id
        WHERE p.project_id = %s
    """, (project_id,), fetchone=True)
    if not project:
        abort(404)

    # Fetch assignment if any
    assignment = db.query("""
        SELECT a.*, f.full_name AS freelancer_name
        FROM Project_Assignment a
        JOIN freelancer f ON a.freelancer_id = f.freelancer_id
        WHERE a.project_id = %s
    """, (project_id,), fetchone=True)

    # Determine allowed next statuses (only for the owning client)
    is_owner = (session.get("role") == "client" and
                session.get("user_id") == project["client_id"])
    allowed_transitions = []
    if is_owner:
        status = project["status"]
        if status == "Assigned":
            allowed_transitions = ["In Progress", "Cancelled"]
        elif status == "In Progress":
            allowed_transitions = ["Completed", "Cancelled"]
        elif status == "Open":
            allowed_transitions = ["Cancelled"]

    if request.method == "POST" and is_owner:
        new_status = request.form.get("new_status")

        if new_status not in allowed_transitions:
            flash("Invalid status transition.", "error")
            return redirect(url_for("project_status", project_id=project_id))

        try:
            # Build transaction statements
            stmts = []

            # Update project status
            stmts.append((
                "UPDATE Project SET status = %s WHERE project_id = %s",
                (new_status, project_id)
            ))

            # If Completed or Cancelled, also update assignment status
            if new_status in ("Completed", "Cancelled") and assignment:
                stmts.append((
                    "UPDATE Project_Assignment SET assignment_status = %s WHERE project_id = %s",
                    (new_status, project_id)
                ))

            db.execute_transaction(stmts)
            flash(f"Project status updated to {new_status}.", "success")
            return redirect(url_for("project_status", project_id=project_id))

        except mysql.connector.Error as e:
            if e.errno == 1644:
                flash(e.msg, "error")
            else:
                flash(f"Database error: {e.msg}", "error")
            return redirect(url_for("project_status", project_id=project_id))

    # Status timeline steps
    all_statuses = ["Open", "Assigned", "In Progress", "Completed"]
    cancelled = project["status"] == "Cancelled"

    return render_template("project_status.html", project=project,
                           assignment=assignment,
                           allowed_transitions=allowed_transitions,
                           is_owner=is_owner, all_statuses=all_statuses,
                           cancelled=cancelled)


@app.route("/assignments/mine")
def my_assignments():
    """
    Freelancer's page: list all their assignments with project title,
    agreed amount, dates, and status.
    """
    if not require_role("freelancer"):
        return redirect(url_for("switch_user"))

    # Fetch assignments for the logged-in freelancer
    assignments = db.query("""
        SELECT a.*, p.title AS project_title, p.status AS project_status
        FROM Project_Assignment a
        JOIN Project p ON a.project_id = p.project_id
        WHERE a.freelancer_id = %s
        ORDER BY a.start_date DESC
    """, (session["user_id"],), fetchall=True)

    return render_template("my_assignments.html", assignments=assignments)


# ===========================================================================
# Error handlers
# ===========================================================================

@app.errorhandler(404)
def page_not_found(e):
    """Custom 404 page."""
    return render_template("404.html"), 404


@app.errorhandler(mysql.connector.Error)
def database_error(e):
    """Show a readable page when the database is unreachable or login fails."""
    return render_template("500.html", detail=(
        f"Database problem: {e}. Check DB_USER, DB_PASSWORD and DB_NAME in your "
        ".env file and make sure MariaDB is running.")), 500


@app.errorhandler(500)
def server_error(e):
    """Custom 500 page."""
    return render_template("500.html"), 500


# ---------------------------------------------------------------------------
# Run (development)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5004)  # distinct port per module so all can run together
