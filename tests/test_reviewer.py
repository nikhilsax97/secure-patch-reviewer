from patch_reviewer.reviewer import review_diff


def wrap_added_line(line: str, file_name: str = "app.py") -> str:
    return f"""--- a/{file_name}
+++ b/{file_name}
@@ -1,1 +1,2 @@
 safe = True
+{line}
"""


def test_flags_hardcoded_secret():
    findings = review_diff(wrap_added_line('api_key = "1234567890abcdef"'))
    assert [finding.rule_id for finding in findings] == ["POSSIBLE-HARDCODED-SECRET"]
    assert findings[0].severity == "critical"


def test_flags_shell_true_and_eval():
    diff = """--- a/runner.py
+++ b/runner.py
@@ -1,1 +1,3 @@
 import subprocess
+subprocess.run(command, shell=True)
+result = eval(user_input)
"""
    rule_ids = {finding.rule_id for finding in review_diff(diff)}
    assert rule_ids == {"PY-SUBPROCESS-SHELL", "PY-EVAL-EXEC"}


def test_flags_disabled_tls_verification():
    findings = review_diff(wrap_added_line("requests.get(url, verify=False)"))
    assert findings[0].rule_id == "TLS-VERIFY-DISABLED"


def test_ignores_matching_text_in_comments():
    findings = review_diff(wrap_added_line("# example: verify=False"))
    assert findings == []


def test_safe_change_has_no_findings():
    diff = """--- a/auth.py
+++ b/auth.py
@@ -1,1 +1,2 @@
 def verify(token):
+    return hmac.compare_digest(token, expected)
"""
    assert review_diff(diff) == []


def test_records_file_and_line_number():
    findings = review_diff(wrap_added_line("debug=True", "server.py"))
    assert findings[0].file_path == "server.py"
    assert findings[0].line_number == 2
