{
    "name": "BLS Timesheet Start/Stop",
    "summary": "Start/Stop timestamps on timesheets; sync with unit_amount; hooks for Project & Field Service.",
    "version": "18.0.1.0.0",
    "category": "Services/Timesheets",
    "author": "Bilsas INC.",
    "license": "LGPL-3",
    "depends": [
        "hr_timesheet", 
        "project", 
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/account_analytic_line_views.xml",
    ],
    "installable": True,
    "application": False,
}