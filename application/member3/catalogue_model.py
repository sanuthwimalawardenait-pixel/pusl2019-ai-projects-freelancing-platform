"""
catalogue_model.py - ALL the SQL for Member 3 (AI Skills and Services).

Routes call these functions; no route writes SQL itself. Every query uses
%s placeholders (parameterised), never string-pasted user input.

Other members can reuse:
  active_skills() / active_services()        - for Member 4's requirement drop-downs
                                                (only ACTIVE items, grouped by category)
  freelancer_skills(id) / freelancer_services(id) - for Member 1's profile page
"""

from db import query, execute

# Must match CHECK chk_fs_proficiency in 03_m3_catalogue_schema.sql exactly.
PROFICIENCY_LEVELS = ["Beginner", "Intermediate", "Advanced", "Expert"]


# ===========================================================================
# Categories
# ===========================================================================

def categories(active_only=True):
    sql = """SELECT c.category_id, c.category_name, c.description, c.is_active,
                    (SELECT COUNT(*) FROM ai_skill s   WHERE s.category_id  = c.category_id) AS skill_count,
                    (SELECT COUNT(*) FROM ai_service sv WHERE sv.category_id = c.category_id) AS service_count
               FROM ai_category c"""
    if active_only:
        sql += " WHERE c.is_active = 1"
    sql += " ORDER BY c.category_name"
    return query(sql)


def add_category(name, description):
    execute("INSERT INTO ai_category (category_name, description) VALUES (%s, %s)",
            (name, description or None))


def update_category(cat_id, name, description):
    execute("UPDATE ai_category SET category_name = %s, description = %s WHERE category_id = %s",
            (name, description or None, cat_id))


# ===========================================================================
# Skills
# ===========================================================================

def skills(category_id=None, keyword="", active_only=True):
    """Skills with their category name and how many freelancers have each one."""
    sql = """SELECT s.skill_id, s.skill_name, s.description, s.is_active,
                    s.category_id, c.category_name,
                    COUNT(fs.freelancer_id) AS freelancer_count
               FROM ai_skill s
               JOIN ai_category c ON c.category_id = s.category_id
               LEFT JOIN freelancer_skill fs ON fs.skill_id = s.skill_id
              WHERE 1 = 1"""
    params = []
    if active_only:
        sql += " AND s.is_active = 1 AND c.is_active = 1"
    if category_id is not None:
        sql += " AND s.category_id = %s"
        params.append(category_id)
    if keyword:
        sql += " AND (s.skill_name LIKE %s OR s.description LIKE %s)"
        params += [f"%{keyword}%", f"%{keyword}%"]
    sql += """ GROUP BY s.skill_id, s.skill_name, s.description, s.is_active, s.category_id, c.category_name
               ORDER BY c.category_name, s.skill_name"""
    return query(sql, params)


def add_skill(name, category_id, description):
    execute("INSERT INTO ai_skill (skill_name, category_id, description) VALUES (%s, %s, %s)",
            (name, category_id, description or None))


def update_skill(skill_id, name, category_id, description):
    execute("UPDATE ai_skill SET skill_name = %s, category_id = %s, description = %s WHERE skill_id = %s",
            (name, category_id, description or None, skill_id))


# ===========================================================================
# Services
# ===========================================================================

def services(category_id=None, keyword="", active_only=True):
    sql = """SELECT sv.service_id, sv.service_name, sv.description, sv.standard_rate, sv.is_active,
                    sv.category_id, c.category_name,
                    COUNT(fsv.freelancer_id) AS freelancer_count
               FROM ai_service sv
               JOIN ai_category c ON c.category_id = sv.category_id
               LEFT JOIN freelancer_service fsv ON fsv.service_id = sv.service_id
              WHERE 1 = 1"""
    params = []
    if active_only:
        sql += " AND sv.is_active = 1 AND c.is_active = 1"
    if category_id is not None:
        sql += " AND sv.category_id = %s"
        params.append(category_id)
    if keyword:
        sql += " AND (sv.service_name LIKE %s OR sv.description LIKE %s)"
        params += [f"%{keyword}%", f"%{keyword}%"]
    sql += """ GROUP BY sv.service_id, sv.service_name, sv.description, sv.standard_rate,
                        sv.is_active, sv.category_id, c.category_name
               ORDER BY c.category_name, sv.service_name"""
    return query(sql, params)


def add_service(name, category_id, description, rate):
    execute("INSERT INTO ai_service (service_name, category_id, description, standard_rate) VALUES (%s, %s, %s, %s)",
            (name, category_id, description or None, rate))


def update_service(service_id, name, category_id, description, rate):
    execute("""UPDATE ai_service SET service_name = %s, category_id = %s, description = %s, standard_rate = %s
                WHERE service_id = %s""",
            (name, category_id, description or None, rate, service_id))


# ===========================================================================
# Activate / deactivate / delete (shared by the three catalogue tables).
# Table and key names come from this fixed whitelist, never from user input,
# so putting them into the SQL string is safe.
# ===========================================================================

CATALOGUE_TABLES = {
    "category": ("ai_category", "category_id"),
    "skill": ("ai_skill", "skill_id"),
    "service": ("ai_service", "service_id"),
}


def set_active(item_type, item_id, active):
    table, key = CATALOGUE_TABLES[item_type]
    execute(f"UPDATE {table} SET is_active = %s WHERE {key} = %s", (1 if active else 0, item_id))


def delete_item(item_type, item_id):
    """Hard delete. If the row is still used, ON DELETE RESTRICT makes MySQL
    refuse with error 1451, which the route turns into "deactivate it instead"."""
    table, key = CATALOGUE_TABLES[item_type]
    return execute(f"DELETE FROM {table} WHERE {key} = %s", (item_id,))


# ===========================================================================
# Freelancers (Member 1 owns the table; I only read id, name and status)
# ===========================================================================

def freelancers():
    return query("SELECT freelancer_id, full_name, account_status FROM freelancer ORDER BY full_name")


def freelancer(freelancer_id):
    return query("SELECT freelancer_id, full_name, account_status FROM freelancer WHERE freelancer_id = %s",
                 (freelancer_id,), one=True)


# ===========================================================================
# Freelancer <-> skill (junction table freelancer_skill)
# ===========================================================================

def freelancer_skills(freelancer_id):
    return query("""SELECT fs.skill_id, s.skill_name, c.category_name, s.is_active,
                           fs.proficiency_level, fs.years_experience, fs.added_at
                      FROM freelancer_skill fs
                      JOIN ai_skill s    ON s.skill_id    = fs.skill_id
                      JOIN ai_category c ON c.category_id = s.category_id
                     WHERE fs.freelancer_id = %s
                     ORDER BY c.category_name, s.skill_name""", (freelancer_id,))


def add_freelancer_skill(freelancer_id, skill_id, level, years):
    execute("""INSERT INTO freelancer_skill (freelancer_id, skill_id, proficiency_level, years_experience)
               VALUES (%s, %s, %s, %s)""", (freelancer_id, skill_id, level, years))


def update_freelancer_skill(freelancer_id, skill_id, level, years):
    return execute("""UPDATE freelancer_skill SET proficiency_level = %s, years_experience = %s
                       WHERE freelancer_id = %s AND skill_id = %s""", (level, years, freelancer_id, skill_id))


def remove_freelancer_skill(freelancer_id, skill_id):
    return execute("DELETE FROM freelancer_skill WHERE freelancer_id = %s AND skill_id = %s",
                   (freelancer_id, skill_id))


# ===========================================================================
# Freelancer <-> service (junction table freelancer_service)
# ===========================================================================

def freelancer_services(freelancer_id):
    return query("""SELECT fsv.service_id, sv.service_name, c.category_name, sv.is_active,
                           sv.standard_rate, fsv.custom_rate, fsv.delivery_days, fsv.added_at
                      FROM freelancer_service fsv
                      JOIN ai_service sv ON sv.service_id  = fsv.service_id
                      JOIN ai_category c ON c.category_id = sv.category_id
                     WHERE fsv.freelancer_id = %s
                     ORDER BY c.category_name, sv.service_name""", (freelancer_id,))


def add_freelancer_service(freelancer_id, service_id, rate, days):
    execute("""INSERT INTO freelancer_service (freelancer_id, service_id, custom_rate, delivery_days)
               VALUES (%s, %s, %s, %s)""", (freelancer_id, service_id, rate, days))


def update_freelancer_service(freelancer_id, service_id, rate, days):
    return execute("""UPDATE freelancer_service SET custom_rate = %s, delivery_days = %s
                       WHERE freelancer_id = %s AND service_id = %s""", (rate, days, freelancer_id, service_id))


def remove_freelancer_service(freelancer_id, service_id):
    return execute("DELETE FROM freelancer_service WHERE freelancer_id = %s AND service_id = %s",
                   (freelancer_id, service_id))


# ===========================================================================
# Search (M3-FR7)
# ===========================================================================

def search_freelancers(skill_ids, match_all, min_level, service_id, category_id):
    """
    Find ACTIVE freelancers.
      skill_ids   - skills to look for
      match_all   - True: must have ALL the skills; False: ANY of them
      min_level   - minimum proficiency for those skills ('' = any)
      service_id  - must offer this service (None = any)
      category_id - must have a skill OR service in this category (None = any)

    "Has ALL skills" counts the matching skill rows per freelancer and keeps
    those whose COUNT(DISTINCT skill_id) equals the number of skills asked for.
    """
    params = []
    sql = """SELECT f.freelancer_id, f.full_name
               FROM freelancer f
              WHERE f.account_status = 'Active'"""

    if skill_ids:
        placeholders = ", ".join(["%s"] * len(skill_ids))
        level_sql = ""
        if min_level in PROFICIENCY_LEVELS:
            # FIELD() turns a level into 1..4 so levels can be compared
            level_sql = """ AND FIELD(fs.proficiency_level,'Beginner','Intermediate','Advanced','Expert')
                              >= FIELD(%s,'Beginner','Intermediate','Advanced','Expert')"""
        sql += f""" AND f.freelancer_id IN (
                     SELECT fs.freelancer_id
                       FROM freelancer_skill fs
                      WHERE fs.skill_id IN ({placeholders}) {level_sql}
                      GROUP BY fs.freelancer_id
                     HAVING COUNT(DISTINCT fs.skill_id) >= %s)"""
        params += skill_ids
        if level_sql:
            params.append(min_level)
        params.append(len(skill_ids) if match_all else 1)

    if service_id is not None:
        sql += """ AND EXISTS (SELECT 1 FROM freelancer_service fsv
                                WHERE fsv.freelancer_id = f.freelancer_id AND fsv.service_id = %s)"""
        params.append(service_id)

    if category_id is not None:
        sql += """ AND (EXISTS (SELECT 1 FROM freelancer_skill fs2
                                  JOIN ai_skill s2 ON s2.skill_id = fs2.skill_id
                                 WHERE fs2.freelancer_id = f.freelancer_id AND s2.category_id = %s)
                     OR EXISTS (SELECT 1 FROM freelancer_service fsv2
                                  JOIN ai_service sv2 ON sv2.service_id = fsv2.service_id
                                 WHERE fsv2.freelancer_id = f.freelancer_id AND sv2.category_id = %s))"""
        params += [category_id, category_id]

    sql += " ORDER BY f.full_name"
    results = query(sql, params)

    # Attach each freelancer's skills and services for display
    for f in results:
        f["skills"] = freelancer_skills(f["freelancer_id"])
        f["services"] = freelancer_services(f["freelancer_id"])
    return results


# ===========================================================================
# Drop-downs for other modules (M3-FR8)
# Member 4's requirement form should list only ACTIVE skills/services:
#   skills = catalogue_model.active_skills()   -> pass to the template, then
#   {% from "m3_macros.html" import skill_select %} {{ skill_select(skills) }}
# Or in plain SQL:  SELECT skill_id, skill_name FROM ai_skill WHERE is_active = 1
# ===========================================================================

def active_skills():
    return skills()


def active_services():
    return services()
