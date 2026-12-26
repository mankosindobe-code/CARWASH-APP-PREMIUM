
class SyncManager:
    def __init__(self, database):
        self.database = database

    def get_pending_sales(self):
        with self.database.connect() as db:
            rows = db.execute("""
                SELECT * FROM sales
                WHERE synced = 0
                ORDER BY created_at ASC
            """).fetchall()

            return [dict(row) for row in rows]

    def mark_sale_synced(self, sale_id):
        with self.database.connect() as db:
            db.execute("""
                UPDATE sales
                SET synced = 1
                WHERE id = ?
            """, (sale_id,))

    def pending_count(self):
        with self.database.connect() as db:
            row = db.execute("""
                SELECT COUNT(*) AS total
                FROM sales
                WHERE synced = 0
            """).fetchone()

            return row["total"]

    def is_online_ready(self):
        return self.pending_count() >= 0
