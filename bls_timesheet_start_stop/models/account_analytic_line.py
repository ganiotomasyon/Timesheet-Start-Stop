from odoo import api, fields, models, _
from datetime import timedelta

class AccountAnalyticLine(models.Model):
    _inherit = "account.analytic.line"

    start_time = fields.Datetime(string="Start Time")
    stop_time = fields.Datetime(string="Stop Time")

    @api.onchange("unit_amount")
    def _onchange_unit_amount_update_stop(self):
        """
        If user edits unit_amount (hours) and we have a start_time, adjust stop_time accordingly.
        """
        for line in self:
            if line.start_time and line.unit_amount and line.unit_amount >= 0:
                line.stop_time = line.start_time + timedelta(hours=line.unit_amount)

    @api.onchange("start_time", "stop_time")
    def _onchange_times_update_unit_amount(self):
        """
        If user edits start/stop, recompute unit_amount in hours.
        """
        for line in self:
            if line.start_time and line.stop_time and line.stop_time >= line.start_time:
                delta = line.stop_time - line.start_time
                line.unit_amount = delta.total_seconds() / 3600.0

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for rec, vals in zip(records, vals_list):
            rec._sync_duration_with_times(vals_changed=vals.keys())
        return records

    def write(self, vals):
        res = super().write(vals)
        self._sync_duration_with_times(vals_changed=vals.keys())
        return res

    def _sync_duration_with_times(self, vals_changed=None):
        """
        Keep `unit_amount` and (start_time, stop_time) consistent after create/write.
        Priority rules:
        1) If start & stop provided/changed -> recompute unit_amount.
        2) Else if unit_amount changed and start_time exists -> recompute stop_time.
        (No change if insufficient data.)
        """
        if not self:
            return
        for line in self:
            changed = set(vals_changed or [])
            have_both_times = bool(line.start_time and line.stop_time and line.stop_time >= line.start_time)
            if {"start_time", "stop_time"} & changed and have_both_times:
                delta = line.stop_time - line.start_time
                hours = max(0.0, delta.total_seconds() / 3600.0)
                super(AccountAnalyticLine, line).write({"unit_amount": hours})
            elif "unit_amount" in changed and line.start_time and line.unit_amount is not None:
                # Guard: start_time must be a real datetime (False means unset)
                new_stop = line.start_time + timedelta(hours=float(line.unit_amount or 0.0))
                super(AccountAnalyticLine, line).write({"stop_time": new_stop})