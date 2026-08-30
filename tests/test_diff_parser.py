from patch_reviewer.diff_parser import parse_added_lines


def test_tracks_new_file_line_numbers():
    diff = """--- a/app.py
+++ b/app.py
@@ -10,3 +10,4 @@
 context = True
-old = 1
+new = 2
+debug = True
 final = 3
"""
    lines = parse_added_lines(diff)
    assert [(line.line_number, line.text) for line in lines] == [
        (11, "new = 2"),
        (12, "debug = True"),
    ]


def test_returns_empty_for_non_diff_text():
    assert parse_added_lines("hello\nworld") == []
