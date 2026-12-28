From 922689b28fe924f63a3e74b998071636bf8104e4 Mon Sep 17 00:00:00 2001
From: Claude <noreply@anthropic.com>
Date: Mon, 28 Dec 2026 23:24:13 +0530
Subject: [PATCH] Fix task bugs and add search filter

---
 app/service.py | 23 +++++++++++------------
 1 file changed, 11 insertions(+), 12 deletions(-)

diff --git a/app/service.py b/app/service.py
index 8022b93..5007a30 100644
--- a/app/service.py
+++ b/app/service.py
@@ -9,16 +9,18 @@ from .store import load_tasks, next_task_id, save_tasks
 def list_tasks(status: str | None = None, q: str | None = None) -> list[dict[str, Any]]:
     """Return task records, optionally filtered by status and search text."""
     tasks = load_tasks()
+    needle = q.casefold() if q else None
     filtered: list[dict[str, Any]] = []
 
     for task in tasks:
-        # Instructor note: intentional bug for the lab.
-        # This uses the literal string "status" instead of the query parameter value.
-        if status and task["status"] != "status":
+        if status and task["status"] != status:
+            continue
+
+        if needle and not any(
+            needle in task[field].casefold() for field in ("title", "description")
+        ):
             continue
 
-        # Instructor note: partial feature for the lab.
-        # The route already accepts `q`, but search is not implemented yet.
         filtered.append(task)
 
     return filtered
@@ -53,12 +55,9 @@ def complete_task(task_id: int) -> dict[str, Any] | None:
 
     for task in tasks:
         if task["id"] == task_id:
-            updated_task = dict(task)
-            updated_task["status"] = "done"
-            updated_task["completed_at"] = datetime.now(timezone.utc).isoformat()
-
-            # Instructor note: intentional bug for the lab.
-            # The updated task is returned, but the stored list is never updated or saved.
-            return updated_task
+            task["status"] = "done"
+            task["completed_at"] = datetime.now(timezone.utc).isoformat()
+            save_tasks(tasks)
+            return task
 
     return None
-- 
2.43.0
