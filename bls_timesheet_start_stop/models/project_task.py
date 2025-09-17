from odoo import api, fields, models

class ProjectTask(models.Model):
    _inherit = "project.task"

    def button_start_work(self):
        # Call original behavior first (if defined in your stack)
        res = super().button_start_work() if hasattr(super(), "button_start_work") else None
        
        for task in self:
            # Create/prepare a running timesheet line for current user (no stop_time yet)
            employee = task.env.user.employee_id
            aal_vals = {
                "name": task.name or "/",
                "project_id": task.project_id.id,
                "task_id": task.id,
                "employee_id": employee.id if employee else False,
                "user_id": task.env.user.id,
                "start_time": fields.Datetime.now(),
                "stop_time": False,
                "unit_amount": 0.0,
                "is_timesheet": True,
            }
            # Optional: reuse existing running line if any
            running = task.env["account.analytic.line"].search([
                ("task_id", "=", task.id),
                ("user_id", "=", task.env.user.id),
                ("stop_time", "=", False),
                ("is_timesheet", "=", True),
            ], limit=1)
            if running:
                # already running; just ensure start_time is set
                if not running.start_time:
                    running.write({"start_time": fields.Datetime.now()})
            else:
                task.env["account.analytic.line"].create(aal_vals)

        return res

    def button_end_work(self):
        res = super().button_end_work() if hasattr(super(), "button_end_work") else None

        for task in self:
            running = task.env["account.analytic.line"].search([
                ("task_id", "=", task.id),
                ("user_id", "=", task.env.user.id),
                ("stop_time", "=", False),
                ("is_timesheet", "=", True),
            ], limit=1, order="id desc")
            if running:
                stop = fields.Datetime.now()
                vals = {"stop_time": stop}
                if running.start_time and stop >= running.start_time:
                    delta = stop - running.start_time
                    vals["unit_amount"] = max(0.0, delta.total_seconds() / 3600.0)
                running.write(vals)
        return res