From 3c46c85e0fb7eaecfc925070513f5a283b7a44ec Mon Sep 17 00:00:00 2001
From: Lab <lab@example.com>
Date: Fri, 1 Jan 2027 13:18:45 +0000
Subject: [PATCH] Fix task bugs and add search filter

---
 app/service.py | 24 ++++++++++++------------
 1 file changed, 12 insertions(+), 12 deletions(-)

diff --git a/app/service.py b/app/service.py
index 8022b93..5b8013f 100644
--- a/app/service.py
+++ b/app/service.py
@@ -9,16 +9,19 @@ from .store import load_tasks, next_task_id, save_tasks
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
+        if needle and not (
+            needle in task["title"].casefold()
+            or needle in task["description"].casefold()
+        ):
             continue
 
-        # Instructor note: partial feature for the lab.
-        # The route already accepts `q`, but search is not implemented yet.
         filtered.append(task)
 
     return filtered
@@ -53,12 +56,9 @@ def complete_task(task_id: int) -> dict[str, Any] | None:
 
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
