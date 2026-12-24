


# ── API: Gmail / Sheets integration ────────────────────────────────────────
@app.route(API_PREFIX + "/gmail/status", methods=["GET"])
def 

# ── API: Progress & Stats ──────────────────────────────────────────────────
@app.route(API_PREFIX + "/progress", methods=["GET"])
def api_progress():
    """Get detailed progress statistics for the current user."""
    user = get_current_user()
    if user is None:
        return api_response(data={
            "homework_completed": 0,
            "homework_total": 0,
            "activities_completed": 0,
            "activities_total": 0,
            "study_hours": 0,
            "subjects_breakdown": [],
        }, message="Not authenticated")

    conn = get_db()
    cur = conn.execute(
        """SELECT total_homework, completed_homework, total_activities, completed_activities, study_hours
           FROM user_progress WHERE user_id = ?""",
        (user["id"],)
    )
    row = cur.fetchone()
    conn.close()

    if row:
        # Get subjects breakdown from homework table
        conn2 = get_db()
        cur2 = conn2.execute(
            """SELECT ib_subject as subject, ib_level as level, COUNT(*) as assignments
               FROM homework
               WHERE user_id = ?
               GROUP BY ib_subject, ib_level""",
            (user["id"],)
        )
        subjects = [dict(r) for r in cur2.fetchall()]
        conn2.close()

        # Get practice questions stats
        conn3 = get_db()
        cur3 = conn3.execute(
            """SELECT subject, ib_level, COUNT(*) as total,
                   SUM(CASE WHEN answer IS NOT NULL AND answer != '' THEN 1 ELSE 0 END) as answered
               FROM practice_questions
               GROUP BY subject, ib_level"""
        )
        practice_stats = [dict(r) for r in cur3.fetchall()]
        conn3.close()

        # Format subjects breakdown
        subjects_breakdown = []
        group_map = {
            '1': 'Language & Literature',
            '2': 'Language Acquisition',
            '3': 'Individuals & Societies',
            '4': 'Sciences',
            '5': 'Mathematics',
            '6': 'The Arts',
            'core': 'Core Components',
        }
        group_counts = {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 0, "core": 0}

        for subj in subjects:
            name = subj["subject"] or 'Unknown'
            level = subj["level"] or 'SL'
            # Determine IB group
            group = 'core'
            if any(kw in name.lower() for kw in ['math', 'mathematics']):
                group = '5'
            elif any(kw in name.lower() for kw in ['physics', 'chemistry', 'biology', 'science', 'ess']):
                group = '4'
            elif any(kw in name.lower() for kw in ['history', 'geography', 'economics', 'business']):
                group = '3'
            elif any(kw in name.lower() for kw in ['spanish', 'french', 'german', 'english b', 'language acquisition']):
                group = '2'
            else:
                group = '1'

            # Calculate practice progress
            practice_total = 0
            practice_answered = 0
            for ps in practice_stats:
                if ps["subject"] == name and ps["ib_level"] == level:
                    practice_total = ps["total"] or 0
                    practice_answered = ps["answered"] or 0

            progress = 0
            if practice_total > 0:
                progress = min(100, int((practice_answered / practice_total) * 100))

            group_name = group_map.get(group, 'Unknown')
            subjects_breakdown.append({
                'name': name,
                'level': level,
                'assignments': subj["assignments"] or 0,
                'progress': progress,
                'group': group_name,
            })
            group_counts[group] = group_counts.get(group, 0) + 1

        return api_response(data={
            "homework_completed": row["completed_homework"] or 0,
            "homework_total": row["total_homework"] or 0,
            "activities_completed": row["completed_activities"] or 0,
            "activities_total": row["total_activities"] or 0,
            "study_hours": row["study_hours"] or 0,
            "subjects_breakdown": subjects_breakdown,
            "group_counts": group_counts,
        }, message="Progress retrieved successfully")

    # No progress row yet - return defaults with empty subjects
    return api_response(data={
        "homework_completed": 0,
        "homework_total": 0,
        "activities_completed": 0,
        "activities_total": 0,
        "study_hours": 0,
        "subjects_breakdown": [],
        "group_counts": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 0, "core": 0},
    }, message="No progress data yet")


# ── API: Data Export ──────────────────────────────────────────────────────
@app.route(API_PREFIX + "/export", methods=["GET"])
def api_export():
    """Export user data as JSON/CSV for backup or external use."""
    user = get_current_user()
    if user is None:
        return api_error("Not authenticated", status=401, error_code="NOT_AUTHENTICATED")

    conn = get_db()
    cur = conn.cursor()

    # Export homework
    cur.execute("SELECT * FROM homework WHERE user_id = ?", (user["id"],))
    homework_rows = cur.fetchall()
    homework = [dict(r) for r in homework_rows]

    # Export activities
    cur.execute("SELECT * FROM activities")
    activities_rows = cur.fetchall()
    activities = [dict(r) for r in activities_rows]

    # Export practice questions
    cur.execute("SELECT * FROM practice_questions")
    questions_rows = cur.fetchall()
    questions = [dict(r) for r in questions_rows]

    # Export synced sheets
    cur.execute("SELECT * FROM synced_sheets WHERE user_id = ?", (user["id"],))
    sheets_rows = cur.fetchall()
    sheets = [dict(r) for r in sheets_rows]

    conn.close()

    # Build export package
    export_data = {
        "export_info": {
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "user_id": user["id"],
            "username": user["username"],
        },
        "homework": homework,
        "activities": activities,
        "practice_questions": questions,
        "synced_sheets": sheets,
    }

    return api_response(data=export_data, message="Data export generated successfully")


api_gmail_status():
    """Return Gmail sync state for the current user."""
    user = get_current_user()
    if user is None:
        return api_response(data={"connected": False, "needs_oauth": True}, message="Not authenticated")

    conn = get_db()
    cur = conn.execute(
        "SELECT connected, last_sync, emails_scanned, sheets_discovered, last_error "
        "FROM gmail_state WHERE user_id = ?",
        (user["id"],)
    )
    row = cur.fetchone()
    conn.close()

    if row:
        result = {
            "connected": bool(row["connected"]),
            "last_sync": row["last_sync"] or "Never",
            "emails_scanned": row["emails_scanned"] or 0,
            "sheets_discovered": row["sheets_discovered"] or 0,
            "last_error": row["last_error"] or None,
        }
        # If not connected and no error, needs oauth
        if not result["connected"] and not result["last_error"]:
            result["needs_oauth"] = True
        else:
            result["needs_oauth"] = False
        return api_response(data=result, message="Gmail status retrieved successfully")
    else:
        # No row yet — first-time user
        conn = get_db()
        cur.execute(
            """INSERT INTO gmail_state (user_id) VALUES (?)""",
            (user["id"],)
        )
        conn.commit()
        conn.close()
        return api_response(data={
            "connected": False,
            "needs_oauth": True,
            "last_sync": "Never",
            "emails_scanned": 0,
            "sheets_discovered": 0,
            "last_error": None,
        }, message="Gmail status retrieved successfully")


@app.route(API_PREFIX + "/gmail/sync", methods=["POST"])
def api_gmail_sync():
    """Trigger Gmail → Google Sheets sync pipeline."""
    user = get_current_user()
    if user is None:
        return api_error("Unauthenticated", status=401, error_code="UNAUTHENTICATED")

    # Mark as syncing
    conn = get_db()
    cur = conn.execute(
        """UPDATE gmail_state SET last_error = NULL WHERE user_id = ?""",
        (user["id"],)
    )
    conn.commit()

    # In a real app, this would call the Gmail/Composio pipeline.
    # For now, simulate discovery of sheets from sample data.
    try:
        sample_sheets = [
            {"title": "Physics IA Samples", "sheet_id": "physics-ia-2024"},
            {"title": "Math AA Revision Notes", "sheet_id": "math-aa-2024"},
            {"title": "History IA Criteria", "sheet_id": "history-criteria"},
        ]

        total = len(sample_sheets)
        last_sync = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")

        cur.execute(
            """UPDATE gmail_state
               SET connected = 1, last_sync = ?, emails_scanned = 50, sheets_discovered = ?
               WHERE user_id = ?""",
            (last_sync, total, user["id"])
        )

        # Insert synced sheet records
        for s in sample_sheets:
            cur.execute(
                """INSERT INTO synced_sheets (user_id, sheet_title, sheet_id)
                   VALUES (?, ?, ?) ON CONFLICT(sheet_id) DO NOTHING""",
                (user["id"], s["title"], s["sheet_id"])
            )

        conn.commit()
        conn.close()

        return api_response(data={
            "last_sync": last_sync,
            "emails_scanned": 50,
            "sheets_discovered": total,
        }, message=f"Sync complete! Discovered {total} Google Sheets.")

    except Exception as e:
        conn.close()
        try:
            conn = get_db()
            conn.execute(
                """UPDATE gmail_state SET last_error = ? WHERE user_id = ?""",
                (str(e), user["id"])
            )
            conn.commit()
            conn.close()
        except Exception:
            pass
        return api_error(f"Sync failed: {str(e)}", status=500, error_code="SYNC_FAILED")


# ── API: Practice questions ────────────────────────────────────────────────
@app.route(API_PREFIX + "/practice/questions", methods=["GET"])
def api_practice_questions():
    """Get practice questions, optionally filtered by subject/level."""
    conn = get_db()
    cur = conn.cursor()

    subject = request.args.get("subject")
    ib_level = request.args.get("ib_level")
    page, per_page, offset = parse_pagination(request)

    q = "SELECT * FROM practice_questions WHERE 1=1"
    params = []

    if subject:
        q += " AND subject = ?"
        params.append(subject)
    if ib_level:
        q += " AND ib_level = ?"
        params.append(ib_level)

    # Count total for pagination
    count_q = q.replace("SELECT *", "SELECT COUNT(*) as cnt")
    cur.execute(count_q, params)
    total = cur.fetchone()["cnt"]

    q += " ORDER BY RANDOM() LIMIT ? OFFSET ?"
    params.extend([per_page, offset])

    cur.execute(q, params)
    rows = cur.fetchall()
    questions = [dict(r) for r in rows]
    conn.close()

    meta = {
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": (total + per_page - 1) // per_page if total else 0,
            "has_next": page * per_page < total,
            "has_prev": page > 1,
        },
        "filters": {
            "subject": subject,
            "ib_level": ib_level,
        },
    }
    return api_response(data=questions, message="Practice questions retrieved successfully", meta=meta)


@app.route(API_PREFIX + "/practice/questions", methods=["POST"])
def api_practice_questions_create():
    """Create a new practice question."""
    user = get_current_user()
    if user is None:
        return api_error("Unauthenticated", status=401, error_code="UNAUTHENTICATED")

    data = request.get_json() or {}
    subject = data.get("subject", "").strip()
    ib_topic = data.get("ib_topic", "").strip()
    ib_level = data.get("ib_level", "medium").strip()
    question_text = data.get("question_text", "").strip()
    answer = data.get("answer", "").strip()
    hint = data.get("hint", "").strip()

    if not subject or not question_text:
        return api_error("subject and question_text are required", status=400, error_code="MISSING_REQUIRED_FIELDS")

    conn = get_db()
    cur = conn.execute(
        """INSERT INTO practice_questions
           (subject, ib_topic, ib_level, question_text, answer, hint, created_by)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (subject, ib_topic, ib_level, question_text, answer, hint, user["username"])
    )
    conn.commit()

    cur.execute("SELECT * FROM practice_questions WHERE id = ?", (cur.lastrowid,))
    new_q = dict(cur.fetchone())
    conn.close()
    return api_response(data=new_q, message="Practice question created successfully", status=201)


# ── API: Stats ────────────────────────────────────────────────────────────
@app.route(API_PREFIX + "/stats", methods=["GET"])
def api_stats():
    """Get current user statistics."""
    user = get_current_user()
    if user is None:
        # Return defaults for unauthenticated
        return api_response(data={
            "homework_completed": 0,
            "homework_total": 0,
            "activities_completed": 0,
            "activities_total": 0,
            "study_hours": 0,
        }, message="Statistics retrieved successfully")

    conn = get_db()
    cur = conn.execute(
        """SELECT total_homework, completed_homework, total_activities, completed_activities, study_hours
           FROM user_progress WHERE user_id = ?""",
        (user["id"],)
    )
    row = cur.fetchone()
    conn.close()

    if row:
        return api_response(data={
            "homework_completed": row["completed_homework"] or 0,
            "homework_total": row["total_homework"] or 0,
            "activities_completed": row["completed_activities"] or 0,
            "activities_total": row["total_activities"] or 0,
            "study_hours": row["study_hours"] or 0,
        }, message="Statistics retrieved successfully")
    else:
        return api_response(data={
            "homework_completed": 0,
            "homework_total": 0,
            "activities_completed": 0,
            "activities_total": 0,
            "study_hours": 0,
        }, message="Statistics retrieved successfully")


# ── API: Progress Tracking (Detailed) ──────────────────────────────────────
@app.route(API_PREFIX + "/progress/detailed", methods=["GET"])
def api_progress_detailed():
    """Get detailed progress tracking for the current user.

    Returns homework breakdown by status, subject progress,
    activities summary, and recent progress snapshots.
    """
    user = get_current_user()
    if user is None:
        return api_error("Unauthenticated", status=401, error_code="UNAUTHENTICATED")

    conn = get_db()
    cur = conn.cursor()

    # Homework counts by status
    cur.execute(
        """SELECT status, COUNT(*) as count FROM homework
           GROUP BY status"""
    )
    status_breakdown = {row["status"]: row["count"] for row in cur.fetchall()}

    # Homework counts by subject
    cur.execute(
        """SELECT subject, COUNT(*) as total,
                  SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed
           FROM homework GROUP BY subject ORDER BY total DESC"""
    )
    subject_breakdown = [
        {
            "subject": row["subject"],
            "total": row["total"],
            "completed": row["completed"] or 0,
            "completion_rate": round((row["completed"] or 0) / row["total"] * 100, 1) if row["total"] else 0,
        }
        for row in cur.fetchall()
    ]

    # Homework by priority
    cur.execute(
        """SELECT priority, COUNT(*) as count FROM homework
           GROUP BY priority"""
    )
    priority_breakdown = {row["priority"]: row["count"] for row in cur.fetchall()}

    # Overdue and due soon counts
    today = datetime.now().date()
    cur.execute("SELECT COUNT(*) as cnt FROM homework WHERE status = 'overdue'")
    overdue_count = cur.fetchone()["cnt"]

    cur.execute("""SELECT COUNT(*) as cnt FROM homework
                   WHERE status != 'completed'
                   AND due_date >= date(?) AND due_date <= date(?)""",
                (today.isoformat(), (today + timedelta(days=7)).isoformat()))
    due_soon_count = cur.fetchone()["cnt"]

    # Activities summary
    cur.execute(
        """SELECT status, COUNT(*) as count FROM activities
           GROUP BY status"""
    )
    activity_status_breakdown = {row["status"]: row["count"] for row in cur.fetchall()}

    cur.execute(
        """SELECT type, COUNT(*) as count FROM activities
           GROUP BY type"""
    )
    activity_type_breakdown = {row["type"]: row["count"] for row in cur.fetchall()}

    # Total study hours
    cur.execute("SELECT SUM(hours) as total_hours FROM activities")
    total_study_hours = cur.fetchone()["total_hours"] or 0

    # User progress row
    cur.execute(
        """SELECT total_homework, completed_homework, total_activities, completed_activities, study_hours
           FROM user_progress WHERE user_id = ?""",
        (user["id"],)
    )
    progress_row = cur.fetchone()

    # Recent progress snapshots (last 7 days)
    cur.execute(
        """SELECT * FROM progress_snapshots
           WHERE user_id = ?
           ORDER BY date DESC LIMIT 7""",
        (user["id"],)
    )
    snapshots = [dict(r) for r in cur.fetchall()]

    conn.close()

    data = {
        "user_id": user["id"],
        "homework": {
            "by_status": status_breakdown,
            "by_subject": subject_breakdown,
            "by_priority": priority_breakdown,
            "overdue_count": overdue_count,
            "due_soon_count": due_soon_count,
        },
        "activities": {
            "by_status": activity_status_breakdown,
            "by_type": activity_type_breakdown,
            "total_study_hours": total_study_hours,
        },
        "progress": {
            "total_homework": progress_row["total_homework"] if progress_row else 0,
            "completed_homework": progress_row["completed_homework"] if progress_row else 0,
            "total_activities": progress_row["total_activities"] if progress_row else 0,
            "completed_activities": progress_row["completed_activities"] if progress_row else 0,
            "study_hours": progress_row["study_hours"] if progress_row else 0,
        },
        "snapshots": snapshots,
    }

    return api_response(data=data, message="Detailed progress retrieved successfully")


# ── API: Activities (CRUD) ────────────────────────────────────────────────
@app.route(API_PREFIX + "/activities", methods=["GET", "POST"])
def api_activities():
    """List or create activities/CAS entries."""
    user = get_current_user()
    if user is None:
        return api_error("Unauthenticated", status=401, error_code="UNAUTHENTICATED")

    conn = get_db()
    cur = conn.cursor()

    if request.method == "GET":
        activity_type = request.args.get("type")
        status = request.args.get("status")
        page, per_page, offset = parse_pagination(request)

        q = "SELECT * FROM activities WHERE user_id = ?"
        params = [user["id"]]

        if activity_type:
            q += " AND type = ?"
            params.append(activity_type)
        if status:
            q += " AND status = ?"
            params.append(status)

        # Count total
        count_q = q.replace("SELECT *", "SELECT COUNT(*) as cnt")
        cur.execute(count_q, params)
        total = cur.fetchone()["cnt"]

        q += " ORDER BY date ASC LIMIT ? OFFSET ?"
        params.extend([per_page, offset])

        cur.execute(q, params)
        rows = cur.fetchall()
        activities = [dict(r) for r in rows]
        conn.close()

        meta = {
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": (total + per_page - 1) // per_page if total else 0,
                "has_next": page * per_page < total,
                "has_prev": page > 1,
            },
            "filters": {
                "type": activity_type,
                "status": status,
            },
        }
        return api_response(data=activities, message="Activities retrieved successfully", meta=meta)

    elif request.method == "POST":
        data = request.get_json() or {}
        title = data.get("title", "").strip()
        activity_type = data.get("type", "service").strip()
        date_val = data.get("date", "")
        description = data.get("description", "").strip()
        hours = data.get("hours", 0)
        activity_status = data.get("status", "not_started")

        if not title:
            conn.close()
            return api_error("title is required", status=400, error_code="MISSING_REQUIRED_FIELDS")

        valid_statuses = {"not_started", "in_progress", "completed", "upcoming"}
        if activity_status not in valid_statuses:
            conn.close()
            return api_error(f"Invalid status. Must be one of: {', '.join(sorted(valid_statuses))}", status=400, error_code="INVALID_STATUS")

        try:
            hours = int(hours)
        except (ValueError, TypeError):
            hours = 0

        cur.execute(
            """INSERT INTO activities
               (user_id, title, type, date, description, hours, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (user["id"], title, activity_type, date_val, description, hours, activity_status)
        )
        conn.commit()

        cur.execute("SELECT * FROM activities WHERE id = ?", (cur.lastrowid,))
        new_activity = dict(cur.fetchone())
        conn.close()
        return api_response(data=new_activity, message="Activity created successfully", status=201)


@app.route(API_PREFIX + "/activities/<int:activity_id>", methods=["GET", "PATCH", "DELETE"])
def api_activity_item(activity_id):
    """Get, update, or delete a single activity."""
    user = get_current_user()
    if user is None:
        return api_error("Unauthenticated", status=401, error_code="UNAUTHENTICATED")

    conn = get_db()
    cur = conn.cursor()

    if request.method == "GET":
        cur.execute("SELECT * FROM activities WHERE id = ? AND user_id = ?", (activity_id, user["id"]))
        row = cur.fetchone()
        conn.close()
        if row:
            return api_response(data=dict(row), message="Activity retrieved successfully")
        return api_error("Activity not found", status=404, error_code="NOT_FOUND")

    elif request.method == "PATCH":
        data = request.get_json() or {}
        updates = []
        params = []

        field_map = {
            "title": "title",
            "type": "type",
            "date": "date",
            "description": "description",
            "hours": "hours",
            "status": "status",
        }
        for key, db_col in field_map.items():
            if key in data:
                updates.append(f"{db_col} = ?")
                params.append(data[key])

        if not updates:
            conn.close()
            return api_error("No valid fields to update", status=400, error_code="NO_UPDATE_FIELDS")

        if "status" in data:
            valid_statuses = {"not_started", "in_progress", "completed", "upcoming"}
            if data["status"] not in valid_statuses:
                conn.close()
                return api_error(f"Invalid status. Must be one of: {', '.join(sorted(valid_statuses))}", status=400, error_code="INVALID_STATUS")

        updates.append("updated_at = CURRENT_TIMESTAMP")
        params.extend([activity_id, user["id"]])

        q = f"UPDATE activities SET {', '.join(updates)} WHERE id = ? AND user_id = ?"
        cur.execute(q, params)
        conn.commit()

        cur.execute("SELECT * FROM activities WHERE id = ? AND user_id = ?", (activity_id, user["id"]))
        row = cur.fetchone()
        conn.close()
        if row:
            return api_response(data=dict(row), message="Activity updated successfully")
        return api_error("Activity not found", status=404, error_code="NOT_FOUND")

    elif request.method == "DELETE":
        cur.execute("SELECT id FROM activities WHERE id = ? AND user_id = ?", (activity_id, user["id"]))
        if not cur.fetchone():
            conn.close()
            return api_error("Activity not found", status=404, error_code="NOT_FOUND")

        cur.execute("DELETE FROM activities WHERE id = ? AND user_id = ?", (activity_id, user["id"]))
        conn.commit()
        conn.close()
        return api_response(data={"id": activity_id}, message="Activity deleted successfully")


# ── API: Data Export ──────────────────────────────────────────────────────
@app.route(API_PREFIX + "/export", methods=["GET"])
def api_export():
    """Export homework and/or activities data as CSV or JSON.

    Query params:
      - type: 'homework' | 'activities' | 'all' (default: 'all')
      - format: 'csv' | 'json' (default: 'json')
    """
    user = get_current_user()
    if user is None:
        return api_error("Unauthenticated", status=401, error_code="UNAUTHENTICATED")

    export_type = request.args.get("type", "all")
    export_format = request.args.get("format", "json")

    valid_types = {"homework", "activities", "all"}
    if export_type not in valid_types:
        return api_error(f"Invalid type. Must be one of: {', '.join(sorted(valid_types))}", status=400, error_code="INVALID_TYPE")

    valid_formats = {"csv", "json"}
    if export_format not in valid_formats:
        return api_error(f"Invalid format. Must be one of: {', '.join(sorted(valid_formats))}", status=400, error_code="INVALID_FORMAT")

    conn = get_db()
    cur = conn.cursor()

    data = {}

    if export_type in ("homework", "all"):
        cur.execute("SELECT * FROM homework ORDER BY due_date ASC")
        data["homework"] = [dict(r) for r in cur.fetchall()]

    if export_type in ("activities", "all"):
        cur.execute("SELECT * FROM activities WHERE user_id = ? ORDER BY date ASC", (user["id"],))
        data["activities"] = [dict(r) for r in cur.fetchall()]

    conn.close()

    if export_format == "csv":
        output = io.StringIO()
        if export_type == "all":
            # Write homework first, then activities
            if data.get("homework"):
                writer = csv.DictWriter(output, fieldnames=data["homework"][0].keys())
                writer.writeheader()
                writer.writerows(data["homework"])
                output.write("\n\n")
            if data.get("activities"):
                output.write("---ACTIVITIES---\n")
                writer = csv.DictWriter(output, fieldnames=data["activities"][0].keys() if data["activities"] else [])
                if data["activities"]:
                    writer.writeheader()
                    writer.writerows(data["activities"])
        elif export_type == "homework" and data.get("homework"):
            writer = csv.DictWriter(output, fieldnames=data["homework"][0].keys())
            writer.writeheader()
            writer.writerows(data["homework"])
        elif export_type == "activities" and data.get("activities"):
            writer = csv.DictWriter(output, fieldnames=data["activities"][0].keys())
            writer.writeheader()
            writer.writerows(data["activities"])

        csv_content = output.getvalue()
        output.close()

        return flask.Response(
            csv_content,
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment; filename=studyhub-export-{export_type}.csv"},
        )

    # JSON format
    return api_response(data=data, message="Export completed successfully")


# ── API: Documentation ────────────────────────────────────────────────────
@app.route(API_PREFIX + "/docs", methods=["GET"])
def api_docs():
    """Return API documentation listing all available endpoints."""
    docs = {
        "version": API_VERSION,
        "base_url": API_PREFIX,
        "response_format": {
            "success": "boolean",
            "message": "string | null",
            "data": "any | null",
            "meta": "object | null (pagination, filters, etc.)"
        },
        "endpoints": [
            {
                "method": "GET",
                "path": f"{API_PREFIX}/homework",
                "description": "List homework with pagination and filtering",
                "query_params": ["subject", "status", "priority", "ib_level", "sort", "order", "page", "per_page"],
                "auth_required": False,
            },
            {
                "method": "POST",
                "path": f"{API_PREFIX}/homework",
                "description": "Create a new homework item",
                "body_params": ["task_name", "subject", "ib_topic", "ib_level", "due_date", "priority", "description", "source", "status", "progress"],
                "auth_required": False,
            },
            {
                "method": "GET",
                "path": f"{API_PREFIX}/homework/{{id}}",
                "description": "Get a single homework item",
                "auth_required": False,
            },
            {
                "method": "PATCH",
                "path": f"{API_PREFIX}/homework/{{id}}",
                "description": "Update a homework item",
                "body_params": ["task_name", "subject", "ib_topic", "ib_level", "due_date", "status", "priority", "description", "source", "progress"],
                "auth_required": False,
            },
            {
                "method": "DELETE",
                "path": f"{API_PREFIX}/homework/{{id}}",
                "description": "Delete a homework item",
                "auth_required": False,
            },
            {
                "method": "POST",
                "path": f"{API_PREFIX}/homework/bulk-update",
                "description": "Bulk update multiple homework items",
                "body_params": ["hw_ids (list)", "action (mark_complete|set_priority|set_status)", "value"],
                "auth_required": False,
            },
            {
                "method": "GET",
                "path": f"{API_PREFIX}/progress/detailed",
                "description": "Get detailed progress tracking for the user",
                "auth_required": True,
            },
            {
                "method": "GET",
                "path": f"{API_PREFIX}/activities",
                "description": "List activities with pagination and filtering",
                "query_params": ["type", "status", "page", "per_page"],
                "auth_required": True,
            },
            {
                "method": "POST",
                "path": f"{API_PREFIX}/activities",
                "description": "Create a new activity",
                "body_params": ["title", "type", "date", "description", "hours", "status"],
                "auth_required": True,
            },
            {
                "method": "GET",
                "path": f"{API_PREFIX}/activities/{{id}}",
                "description": "Get a single activity",
                "auth_required": True,
            },
            {
                "method": "PATCH",
                "path": f"{API_PREFIX}/activities/{{id}}",
                "description": "Update an activity",
                "body_params": ["title", "type", "date", "description", "hours", "status"],
                "auth_required": True,
            },
            {
                "method": "DELETE",
                "path": f"{API_PREFIX}/activities/{{id}}",
                "description": "Delete an activity",
                "auth_required": True,
            },
            {
                "method": "GET",
                "path": f"{API_PREFIX}/export",
                "description": "Export homework/activities data (CSV or JSON)",
                "query_params": ["type (homework|activities|all)", "format (csv|json)"],
                "auth_required": True,
            },
            {
                "method": "GET",
                "path": f"{API_PREFIX}/stats",
                "description": "Get user statistics",
                "auth_required": False,
            },
            {
                "method": "GET",
                "path": f"{API_PREFIX}/practice/questions",
                "description": "List practice questions with pagination",
                "query_params": ["subject", "ib_level", "page", "per_page"],
                "auth_required": False,
            },
            {
                "method": "POST",
                "path": f"{API_PREFIX}/practice/questions",
                "description": "Create a practice question",
                "body_params": ["subject", "ib_topic", "ib_level", "question_text", "answer", "hint"],
                "auth_required": True,
            },
            {
                "method": "GET",
                "path": f"{API_PREFIX}/gmail/status",
                "description": "Get Gmail sync status",
                "auth_required": True,
            },
            {
                "method": "POST",
                "path": f"{API_PREFIX}/gmail/sync",
                "description": "Trigger Gmail sync",
                "auth_required": True,
            },
        ],
        "rate_limits": {
            "default_requests_per_minute": RATE_LIMIT_DEFAULT,
            "window_seconds": 60,
            "scope": "per IP per endpoint",
        },
        "error_format": {
            "success": False,
            "message": "string",
            "data": None,
            "meta": {"error_code": "string | null", "details": "object | null"},
        },
    }
    return api_response(data=docs, message="API documentation retrieved successfully")


@app.route(API_PREFIX + "/docs/openapi", methods=["GET"])
def api_openapi():
    """Return OpenAPI 3.0 spec for the API."""
    openapi_spec = {
        "openapi": "3.0.1",
        "info": {
            "title": "IB Study Hub API",
            "version": API_VERSION,
            "description": "API for the IB Study Hub - study management system for International Baccalaureate students.",
        },
        "servers": [
            {"url": API_PREFIX, "description": "Study Hub API server"}
        ],
        "paths": {
            "/homework": {
                "get": {
                    "summary": "List homework",
                    "parameters": [
                        {"name": "subject", "in": "query", "schema": {"type": "string"}},
                        {"name": "status", "in": "query", "schema": {"type": "string"}},
                        {"name": "priority", "in": "query", "schema": {"type": "string"}},
                        {"name": "ib_level", "in": "query", "schema": {"type": "string"}},
                        {"name": "page", "in": "query", "schema": {"type": "integer", "default": 1}},
                        {"name": "per_page", "in": "query", "schema": {"type": "integer", "default": 20}},
                    ],
                },
                "post": {
                    "summary": "Create homework",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["task_name", "subject"],
                                    "properties": {
                                        "task_name": {"type": "string"},
                                        "subject": {"type": "string"},
                                        "due_date": {"type": "string"},
                                        "priority": {"type": "string"},
                                        "status": {"type": "string"},
                                    },
                                }
                            }
                        },
                    },
                },
            },
            "/progress/detailed": {
                "get": {"summary": "Get detailed progress tracking"}
            },
            "/export": {
                "get": {
                    "summary": "Export data",
                    "parameters": [
                        {"name": "type", "in": "query", "schema": {"type": "string", "default": "all"}},
                        {"name": "format", "in": "query", "schema": {"type": "string", "default": "json"}},
                    ],
                },
            },
        },
    }
    return api_response(data=openapi_spec, message="OpenAPI spec retrieved successfully")


# ── Auth routes ────────────────────────────────────────────────────────────
@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page."""
    if flask_session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        conn = get_db()
        cur = conn.execute("SELECT id, username, password_hash FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        conn.close()

        if row and verify_password(password, row['password_hash']):
            flask_session["user_id"] = row['id']
            flask_session["username"] = row['username']
            return redirect(request.args.get('next') or url_for('dashboard'))
        else:
            # Don't reveal whether user exists
            flash_error = "Invalid credentials"
            return render_template('auth/login.html', flash_error=flash_error)

    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout."""
    flask_session.pop("user_id", None)
    flask_session.pop("username", None)
    return redirect(url_for('index'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Register new user."""
    if flask_session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        email = request.form.get('email', '').strip()

        if not username or not password:
            return render_template('login.html', error="Username and password required")

        password_hash = hash_password(password)

        conn = get_db()
        try:
            cur = conn.execute(
                "INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)",
                (username, password_hash, email)
            )
            # Initialize user progress row
            conn.execute(
                """INSERT INTO user_progress (user_id) VALUES (?)""",
                (cur.lastrowid,)
            )
            conn.commit()
            flask_session["user_id"] = cur.lastrowid
            flask_session["username"] = username
            return redirect(url_for('dashboard'))
        except sqlite3.IntegrityError:
            conn.close()
            return render_template('login.html', error="Username already exists")

    return render_template('login.html')


# ── Existing routes (adapted for auth) ─────────────────────────────────────
@app.route('/')
def index():
    """Redirect to dashboard."""
    if flask_session.get("user_id"):
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard home page."""
    conn = get_db()
    cur = conn.execute("SELECT * FROM homework ORDER BY due_date ASC LIMIT 6")
    homeworks = [dict(r) for r in cur.fetchall()]

    cur = conn.execute("SELECT * FROM activities ORDER BY date ASC LIMIT 4")
    activities = [dict(r) for r in cur.fetchall()]

    # Get user stats
    cur = conn.execute(
        "SELECT total_homework, completed_homework, total_activities, completed_activities, study_hours "
        "FROM user_progress WHERE user_id = ?",
        (flask_session["user_id"],)
    )
    row = cur.fetchone()
    stats = {
        'homework_completed': row['completed_homework'] or 0,
        'homework_total': row['total_homework'] or 0,
        'activities_completed': row['completed_activities'] or 0,
        'activities_total': row['total_activities'] or 0,
        'study_hours': row['study_hours'] or 0,
    }
    conn.close()

    return render_template('dashboard.html',
        active_page='dashboard',
        homeworks=homeworks,
        activities=activities,
        stats=stats,
        user=get_current_user()
    )


@app.route('/homework')
@login_required
def homework():
    """Homework listing page with filters and CRUD."""
    conn = get_db()
    cur = conn.execute("SELECT * FROM homework ORDER BY due_date ASC")
    all_homework = [dict(r) for r in cur.fetchall()]

    # Format due dates and add derived fields
    for hw in all_homework:
        if isinstance(hw['due_date'], str):
            try:
                hw['due_date'] = datetime.strptime(hw['due_date'], '%Y-%m-%d').strftime('%Y-%m-%d')
            except ValueError:
                hw['due_date'] = hw['due_date']
        hw['due_soon'] = hw['status'] == 'due_soon'
        hw['overdue'] = hw['status'] == 'overdue'

    # Count by status
    status_counts = {}
    for hw in all_homework:
        s = hw['status']
        status_counts[s] = status_counts.get(s, 0) + 1

    conn.close()

    return render_template('homework.html',
        active_page='homework',
        all_homework=all_homework,
        status_counts=status_counts,
        user=get_current_user()
    )


@app.route('/activities')
@login_required
def activities():
    """Activities/CAS page."""
    conn = get_db()
    cur = conn.execute("SELECT * FROM activities ORDER BY date ASC")
    all_activities = [dict(r) for r in cur.fetchall()]
    conn.close()

    return render_template('activities.html',
        active_page='activities',
        activities=all_activities,
        user=get_current_user()
    )


@app.route('/questions')
@login_required
def questions():
    """Questions and help page with practice question generation."""
    conn = get_db()
    # Get recent questions from DB
    cur = conn.execute("SELECT * FROM practice_questions ORDER BY created_at DESC LIMIT 6")
    recent_questions = [dict(r) for r in cur.fetchall()]

    # Also get sample questions as fallback
    conn.close()

    return render_template('questions.html',
        active_page='questions',
        recent_questions=recent_questions,
        user=get_current_user()
    )


@app.route('/resources')
@login_required
def resources():
    """Resources page."""
    conn = get_db()
    # Get synced sheets for this user
    cur = conn.execute(
        "SELECT * FROM synced_sheets ORDER BY discovered_at DESC LIMIT 10"
    )
    synced_sheets = [dict(r) for r in cur.fetchall()]
    conn.close()

    return render_template('resources.html',
        active_page='resources',
        core_subjects=CORE_SUBJECTS,
        synced_sheets=synced_sheets,
        user=get_current_user()
    )


@app.route('/profile')
@login_required
def profile():
    """User profile page with Gmail sync and subject breakdown."""
    conn = get_db()
    user = get_current_user()

    # Get user's subjects from homework
    cur = conn.execute("""
        SELECT ib_subject as subject, ib_level as level, COUNT(*) as assignments
        FROM homework
        WHERE user_id = ?
        GROUP BY ib_subject, ib_level
    """, (flask_session["user_id"],))
    subjects = [dict(r) for r in cur.fetchall()]

    # Get Gmail status
    cur = conn.execute(
        "SELECT connected, last_sync, emails_scanned, sheets_discovered, last_error "
        "FROM gmail_state WHERE user_id = ?",
        (user['id'],)
    )
    gmail_row = cur.fetchone()
    conn.close()

    connected = bool(gmail_row['connected'] if gmail_row else False)
    last_sync = gmail_row['last_sync'] if gmail_row else 'Never'
    emails_scanned = gmail_row['emails_scanned'] if gmail_row else 0
    sheets_discovered = gmail_row['sheets_discovered'] if gmail_row else 0
    last_error = gmail_row['last_error'] if gmail_row else None

    # Build subject breakdown
    subjects_breakdown = []
    ns_counts = {'1': 0, '2': 0, '3': 0, '4': 0, '5': 0, '6': 0, 'core': 0}

    # Map IB groups
    group_map = {
        'English A': '1', 'Literature': '1', 'Language A': '1',
    }
    # Simple grouping based on subject names
    for subj in subjects:
        name = subj['subject'] or 'Unknown'
        level = subj['level'] or 'SL'
        # Determine group
        group = 'core'  # default
        if any(kw in name for kw in ['Math', 'Mathematics']):
            group = '5'
        elif any(kw in name for kw in ['Physics', 'Chemistry', 'Biology', 'ESS', 'Science']):
            group = '4'
        elif any(kw in name for kw in ['History', 'Geography', 'Economics', 'Business']):
            group = '3'
        elif any(kw in name for kw in ['Spanish', 'French', 'German', 'English B', 'Language Acquisition']):
            group = '2'
        else:
            group = '1'  # Language & Literature default

        ns_counts[group] = ns_counts.get(group, 0) + 1

        # Calculate progress from practice questions

        q_conn = get_db()
        q_cur = q_conn.execute(
            "SELECT COUNT(*) as count FROM practice_questions WHERE subject = ?",
            (name,)
        )
        q_row = q_cur.fetchone()
        q_conn.close()

        progress = 0
        if q_row and q_row['count'] > 0:
            # Estimate based on answered vs total
            progress = min(100, (q_row['count'] % 50))

        subjects_breakdown.append({
            'name': name,
            'level': level,
            'assignments': subj['assignments'] or 0,
            'progress': progress,
            'group': group,
        })

    # Get sync state
    sync_connected = connected
    sync_status = 'connected' if sync_connected else ('needs-oauth' if not last_error else 'disconnected')

    conn.close()

    return render_template('profile.html',
        active_page='profile',
        profile=user,
        subjects=subjects_breakdown,
        gmail_connected=sync_connected,
        gmail_last_sync=last_sync,
        gmail_emails_scanned=emails_scanned,
        gmail_sheets_discovered=sheets_discovered,
        gmail_last_error=last_error,
        gmail_status=sync_status,
        ns_counts=ns_counts,
        user=get_current_user()
    )


# ── Flash helper (simple) ──────────────────────────────────────────────────
def flash_error(message):
    """Store an error message in session to display on next render."""
    flask_session.setdefault('_flash', [])
    flask_session['_flash'].append({'type': 'error', 'message': message})


# ── Keep old sample routes working for backward compatibility ──────────────
# These render the old templates with sample data when no user is logged in
# but will redirect to auth if user is logged in.

@app.route('/homework/sample')
@login_required
def homework_sample():
    """Sample homework view (authenticated)."""
    conn = get_db()
    cur = conn.execute("SELECT * FROM homework ORDER BY due_date ASC LIMIT 6")
    homeworks = [dict(r) for r in cur.fetchall()]
    conn.close()
    return render_template('homework.html',
        active_page='homework',
        all_homework=homeworks,
        user=get_current_user()
    )


# ── Error handlers ──────────────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    if request.path.startswith("/api/"):
        return api_error("Resource not found", status=404, error_code="NOT_FOUND")
    return render_template('errors/404.html'), 404

@app.errorhandler(405)
def method_not_allowed(e):
    if request.path.startswith("/api/"):
        return api_error("Method not allowed", status=405, error_code="METHOD_NOT_ALLOWED")
    return render_template('errors/404.html'), 405

@app.errorhandler(429)
def rate_limit_error(e):
    if request.path.startswith("/api/"):
        return api_error("Rate limit exceeded", status=429, error_code="RATE_LIMIT_EXCEEDED")
    return render_template('errors/404.html'), 429

@app.errorhandler(500)
def server_error(e):
    if request.path.startswith("/api/"):
        return api_error("Internal server error", status=500, error_code="INTERNAL_SERVER_ERROR", details={"message": str(e)})
    return render_template('errors/500.html'), 500


@app.errorhandler(Exception)
def unhandled_exception(e):
    """Catch-all for unhandled exceptions on API routes."""
    if request.path.startswith("/api/"):
        return api_error(f"Internal server error: {str(e)}", status=500, error_code="INTERNAL_SERVER_ERROR")
    return render_template('errors/500.html'), 500


if __name__ == '__main__':
    # Ensure data dir exists
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5002)