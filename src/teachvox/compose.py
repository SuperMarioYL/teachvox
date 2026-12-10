"""Comment composition — m3_compose_bound_comments, not implemented in v0.1.0.

m3 will draft four slots per student from that student's rows, and every
sentence will carry the ``row_id`` list it was written from. The draft goes
through :mod:`teachvox.cite`, which already enforces the invariant today.

Nothing in this module runs in v0.1.0: ``teachvox compose`` exits non-zero and
says so. No model is called by this version.
"""
