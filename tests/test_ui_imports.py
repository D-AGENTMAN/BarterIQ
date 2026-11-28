import py_compile


def test_ui_files_compile_cleanly():
    py_compile.compile("app.py", doraise=True)
    py_compile.compile("src/ui/review_panel.py", doraise=True)
    py_compile.compile("src/ui/demo_loader.py", doraise=True)
    py_compile.compile("src/ui/styles.py", doraise=True)
