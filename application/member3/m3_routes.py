"""
m3_routes.py - Web pages for Member 3: AI Skills and Services Management.

All pages live in one Flask Blueprint ("m3") under /catalogue, so the group
can plug them into the combined app with one line:
    app.register_blueprint(m3)

Pages
  /catalogue/                 Browse catalogue by category + keyword   (FR2, T6)
  /catalogue/my-skills        Freelancer adds/updates/removes skills   (FR3, FR5, FR6)
  /catalogue/my-services      Freelancer adds/updates/removes services (FR4, FR5)
  /catalogue/search           Find freelancers by skills/service/category (FR7)
  /catalogue/admin            Admin add/edit/deactivate/delete         (FR1, FR9)
  /catalogue/requirement-dropdowns  Drop-downs for Member 4            (FR8, T8)

Forms use Post/Redirect/Get, so refreshing a page never re-submits a form.
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from mysql.connector import Error as DBError

import catalogue_model as m
from helpers import (DEMO_MODE, check_csrf, csrf_token, current_freelancer_id,
                     friendly_db_error, is_admin, to_int, to_money)

m3 = Blueprint("m3", __name__, url_prefix="/catalogue",
               template_folder="templates", static_folder="static", static_url_path="/m3-static")


@m3.app_context_processor
def m3_template_globals():
    """Available in every template: {{ csrf_token() }} and DEMO_MODE."""
    return {"csrf_token": csrf_token, "DEMO_MODE": DEMO_MODE}


# ---------------------------------------------------------------------------
# Public catalogue
# ---------------------------------------------------------------------------
@m3.route("/")
def catalogue():
    category_id = to_int(request.args.get("category"))
    keyword = request.args.get("q", "").strip()
    show = request.args.get("show", "all")
    if show not in ("all", "skills", "services"):
        show = "all"

    skills = m.skills(category_id, keyword) if show != "services" else []
    services = m.services(category_id, keyword) if show != "skills" else []

    # Group skills and services under their category name for display
    grouped = {}
    for s in skills:
        grouped.setdefault(s["category_name"], {"skills": [], "services": []})["skills"].append(s)
    for sv in services:
        grouped.setdefault(sv["category_name"], {"skills": [], "services": []})["services"].append(sv)

    return render_template("m3_catalogue.html", active_nav="catalogue",
                           categories=m.categories(), grouped=dict(sorted(grouped.items())),
                           skill_count=len(skills), service_count=len(services),
                           category_id=category_id, keyword=keyword, show=show)


# ---------------------------------------------------------------------------
# Shared checks for the "my skills" and "my services" forms
# ---------------------------------------------------------------------------
def _editable_freelancer(back, what):
    """Return the freelancer if they may edit, otherwise flash why and return None."""
    fid = current_freelancer_id()
    f = m.freelancer(fid) if fid is not None else None
    if f is None:
        flash("Choose a valid freelancer first.", "error")
        return None
    if f["account_status"] != "Active":
        flash(f"This account is {f['account_status']}, so its {what} cannot be changed.", "error")
        return None
    return f


# ---------------------------------------------------------------------------
# My skills (junction table freelancer_skill)
# ---------------------------------------------------------------------------
@m3.route("/my-skills", methods=["GET", "POST"])
def my_skills():
    if request.method == "POST":
        check_csrf()
        back = url_for("m3.my_skills")
        f = _editable_freelancer(back, "skills")
        if f is None:
            return redirect(back)
        fid = f["freelancer_id"]
        action = request.form.get("action", "")

        if action == "add":
            # Each ticked skill is inserted on its own, so one bad row does not
            # stop the others; we report what worked and what did not.
            ticked = [to_int(x) for x in request.form.getlist("add")]
            ticked = [x for x in ticked if x is not None]
            if not ticked:
                flash("Tick at least one skill to add.", "warning")
                return redirect(back)
            names = {s["skill_id"]: s["skill_name"] for s in m.skills()}
            added = []
            for skill_id in ticked:
                name = names.get(skill_id, f"Skill #{skill_id}")
                level = request.form.get(f"level_{skill_id}", "")
                years = to_int(request.form.get(f"years_{skill_id}"))
                if level not in m.PROFICIENCY_LEVELS:
                    flash(f"{name}: choose a valid proficiency level.", "error")
                    continue
                if years is None or not 0 <= years <= 50:
                    flash(f"{name}: years of experience must be a whole number from 0 to 50.", "error")
                    continue
                try:
                    m.add_freelancer_skill(fid, skill_id, level, years)
                    added.append(name)
                except DBError as e:
                    if e.errno == 1062:   # composite primary key (freelancer_id, skill_id)
                        flash(f'You already have "{name}". Use the Update button in My Skills to change it.', "error")
                    else:
                        flash(f"{name}: {friendly_db_error(e, 'skill')}", "error")
            if added:
                flash("Added: " + ", ".join(added) + ".", "success")
            return redirect(back)

        skill_id = to_int(request.form.get("skill_id"))
        if action == "update" and skill_id is not None:
            level = request.form.get("level", "")
            years = to_int(request.form.get("years"))
            if level not in m.PROFICIENCY_LEVELS or years is None or not 0 <= years <= 50:
                flash("Choose a valid level and enter years from 0 to 50.", "error")
                return redirect(back)
            try:
                m.update_freelancer_skill(fid, skill_id, level, years)
                flash("Skill updated.", "success")
            except DBError as e:
                flash(friendly_db_error(e, "skill"), "error")
            return redirect(back)

        if action == "remove" and skill_id is not None:
            removed = m.remove_freelancer_skill(fid, skill_id)
            flash("Skill removed." if removed else "That skill was already removed.",
                  "success" if removed else "warning")
            return redirect(back)

        flash("Unknown action.", "error")
        return redirect(back)

    fid = current_freelancer_id()
    f = m.freelancer(fid) if fid is not None else None
    my = m.freelancer_skills(fid) if f else []
    return render_template("m3_my_skills.html", active_nav="skills",
                           freelancer=f, my_skills=my, have_ids={s["skill_id"] for s in my},
                           all_skills=m.skills(), levels=m.PROFICIENCY_LEVELS,
                           freelancers=m.freelancers() if DEMO_MODE else [], current_id=fid)


# ---------------------------------------------------------------------------
# My services (junction table freelancer_service)
# ---------------------------------------------------------------------------
@m3.route("/my-services", methods=["GET", "POST"])
def my_services():
    if request.method == "POST":
        check_csrf()
        back = url_for("m3.my_services")
        f = _editable_freelancer(back, "services")
        if f is None:
            return redirect(back)
        fid = f["freelancer_id"]
        action = request.form.get("action", "")

        if action == "add":
            ticked = [to_int(x) for x in request.form.getlist("add")]
            ticked = [x for x in ticked if x is not None]
            if not ticked:
                flash("Tick at least one service to add.", "warning")
                return redirect(back)
            names = {s["service_id"]: s["service_name"] for s in m.services()}
            added = []
            for service_id in ticked:
                name = names.get(service_id, f"Service #{service_id}")
                rate = to_money(request.form.get(f"rate_{service_id}"))
                days = to_int(request.form.get(f"days_{service_id}"))
                if rate is None:
                    flash(f"{name}: enter your rate as a number of 0 or more (up to 2 decimals).", "error")
                    continue
                if days is None or not 1 <= days <= 365:
                    flash(f"{name}: delivery time must be 1 to 365 days.", "error")
                    continue
                try:
                    m.add_freelancer_service(fid, service_id, rate, days)
                    added.append(name)
                except DBError as e:
                    if e.errno == 1062:
                        flash(f'You already offer "{name}". Use the Update button to change your rate or delivery time.', "error")
                    else:
                        flash(f"{name}: {friendly_db_error(e, 'service')}", "error")
            if added:
                flash("Added: " + ", ".join(added) + ".", "success")
            return redirect(back)

        service_id = to_int(request.form.get("service_id"))
        if action == "update" and service_id is not None:
            rate = to_money(request.form.get("rate"))
            days = to_int(request.form.get("days"))
            if rate is None or days is None or not 1 <= days <= 365:
                flash("Enter a rate of 0 or more and a delivery time of 1 to 365 days.", "error")
                return redirect(back)
            try:
                m.update_freelancer_service(fid, service_id, rate, days)
                flash("Service updated.", "success")
            except DBError as e:
                flash(friendly_db_error(e, "service"), "error")
            return redirect(back)

        if action == "remove" and service_id is not None:
            removed = m.remove_freelancer_service(fid, service_id)
            flash("Service removed." if removed else "That service was already removed.",
                  "success" if removed else "warning")
            return redirect(back)

        flash("Unknown action.", "error")
        return redirect(back)

    fid = current_freelancer_id()
    f = m.freelancer(fid) if fid is not None else None
    my = m.freelancer_services(fid) if f else []
    return render_template("m3_my_services.html", active_nav="services",
                           freelancer=f, my_services=my, have_ids={s["service_id"] for s in my},
                           all_services=m.services(),
                           freelancers=m.freelancers() if DEMO_MODE else [], current_id=fid)


# ---------------------------------------------------------------------------
# Search freelancers (read-only, so GET: searches can be bookmarked/linked)
# ---------------------------------------------------------------------------
@m3.route("/search")
def search():
    skill_ids = []
    for x in request.args.getlist("skills"):
        v = to_int(x)
        if v is not None and v not in skill_ids:
            skill_ids.append(v)
    match_all = request.args.get("match", "all") != "any"
    min_level = request.args.get("level", "")
    if min_level not in m.PROFICIENCY_LEVELS:
        min_level = ""
    service_id = to_int(request.args.get("service"))
    category_id = to_int(request.args.get("category"))
    searched = bool(skill_ids) or service_id is not None or category_id is not None

    results = m.search_freelancers(skill_ids, match_all, min_level, service_id, category_id) if searched else []
    return render_template("m3_search.html", active_nav="search",
                           results=results, searched=searched,
                           all_skills=m.skills(), all_services=m.services(), categories=m.categories(),
                           levels=m.PROFICIENCY_LEVELS, skill_ids=skill_ids, match_all=match_all,
                           min_level=min_level, service_id=service_id, category_id=category_id)


# ---------------------------------------------------------------------------
# Admin catalogue maintenance (FR1, FR9)
# ---------------------------------------------------------------------------
TABS = {"category": "Categories", "skill": "Skills", "service": "Services"}
NAME_MAX = {"category": 60, "skill": 80, "service": 100}


@m3.route("/admin", methods=["GET", "POST"])
def admin_catalogue():
    if not is_admin():
        abort(403, "Only administrators can manage the catalogue.")

    tab = request.args.get("tab", "skill")
    if tab not in TABS:
        tab = "skill"

    if request.method == "POST":
        check_csrf()
        item_type = request.form.get("type")
        action = request.form.get("action", "")
        item_id = to_int(request.form.get("id"))
        if item_type not in TABS:
            flash("Unknown catalogue type.", "error")
            return redirect(url_for("m3.admin_catalogue", tab=tab))
        back = url_for("m3.admin_catalogue", tab=item_type)
        label = item_type

        try:
            if action == "save":
                name = request.form.get("name", "").strip()
                description = request.form.get("description", "").strip()
                category_id = to_int(request.form.get("category_id"))
                rate_raw = request.form.get("standard_rate", "").strip()
                rate = None if rate_raw == "" else to_money(rate_raw)

                errors = []
                if not name:
                    errors.append("Name is required.")
                elif len(name) > NAME_MAX[item_type]:
                    errors.append(f"Name must be {NAME_MAX[item_type]} characters or fewer.")
                if len(description) > 255:
                    errors.append("Description must be 255 characters or fewer.")
                if item_type != "category" and category_id is None:
                    errors.append("Choose a category.")
                if item_type == "service" and rate_raw and rate is None:
                    errors.append("Guide price must be a number of 0 or more.")
                if errors:
                    flash(" ".join(errors), "error")
                    return redirect(back)

                if item_id is None:   # add
                    if item_type == "category":
                        m.add_category(name, description)
                    elif item_type == "skill":
                        m.add_skill(name, category_id, description)
                    else:
                        m.add_service(name, category_id, description, rate)
                    flash(f'{label.capitalize()} "{name}" added.', "success")
                else:                 # edit
                    if item_type == "category":
                        m.update_category(item_id, name, description)
                    elif item_type == "skill":
                        m.update_skill(item_id, name, category_id, description)
                    else:
                        m.update_service(item_id, name, category_id, description, rate)
                    flash(f'{label.capitalize()} "{name}" saved.', "success")

            elif action in ("activate", "deactivate") and item_id is not None:
                m.set_active(item_type, item_id, action == "activate")
                flash(f"{label.capitalize()} reactivated." if action == "activate"
                      else f"{label.capitalize()} deactivated. It is hidden from freelancers and project forms.",
                      "success")

            elif action == "delete" and item_id is not None:
                deleted = m.delete_item(item_type, item_id)
                flash(f"{label.capitalize()} deleted." if deleted else "It was already deleted.",
                      "success" if deleted else "warning")
            else:
                flash("Unknown action.", "error")
        except DBError as e:
            flash(friendly_db_error(e, label), "error")
        return redirect(back)

    all_categories = m.categories(active_only=False)
    rows = {"category": lambda: all_categories,
            "skill": lambda: m.skills(active_only=False),
            "service": lambda: m.services(active_only=False)}[tab]()
    return render_template("m3_admin_catalogue.html", active_nav="admin",
                           tabs=TABS, tab=tab, rows=rows, all_categories=all_categories,
                           name_key=f"{tab}_name", id_key=f"{tab}_id")


# ---------------------------------------------------------------------------
# Demo of the drop-downs Member 4's requirement form should use (FR8, T8)
# ---------------------------------------------------------------------------
@m3.route("/requirement-dropdowns")
def requirement_dropdowns():
    return render_template("m3_requirement_dropdowns.html", active_nav="",
                           skills=m.active_skills(), services=m.active_services())
