from analysis import analyze_python


def test_detects_eval():
    result = analyze_python("eval('print(1)')")
    assert any(r["tag"] == "insecure-eval" for r in result)


def test_detects_exec():
    result = analyze_python("exec('print(1)')")
    assert any(r["tag"] == "insecure-eval" for r in result)


def test_detects_os_system():
    result = analyze_python("os.system('ls')")
    assert any(r["tag"] == "command-injection" for r in result)


def test_detects_subprocess_popen():
    result = analyze_python("subprocess.Popen(['ls'])")
    assert any(r["tag"] == "command-injection" for r in result)


def test_detects_subprocess_call():
    result = analyze_python("subprocess.call(['ls'])")
    assert any(r["tag"] == "command-injection" for r in result)


def test_detects_subprocess_run():
    result = analyze_python("subprocess.run(['ls'])")
    assert any(r["tag"] == "command-injection" for r in result)


def test_detects_sql_execute():
    result = analyze_python("cursor.execute('SELECT * FROM users')")
    assert any(r["tag"] == "sql-injection-like" for r in result)


def test_detects_executemany():
    result = analyze_python("cursor.executemany(q, data)")
    assert any(r["tag"] == "sql-injection-like" for r in result)


def test_safe_code_returns_empty():
    result = analyze_python("x = 1 + 2\nprint('hello')")
    assert len(result) == 0


def test_safe_code_with_comments():
    result = analyze_python("# this is safe\ndef hello():\n    return 'hi'")
    assert len(result) == 0


def test_multiple_findings():
    result = analyze_python("eval('x')\nos.system('ls')")
    tags = {r["tag"] for r in result}
    assert "insecure-eval" in tags
    assert "command-injection" in tags


def test_returns_line_info():
    result = analyze_python("eval('x')")
    assert isinstance(result, list)
    for r in result:
        assert "tag" in r
        assert "severity" in r
        assert "source" in r


def test_malformed_code_doesnt_crash():
    result = analyze_python("this is not valid python @@@@ !!!")
    assert isinstance(result, list)


def test_empty_code_returns_empty():
    result = analyze_python("")
    assert result == []


def test_very_large_input_doesnt_hang():
    large = "x = 1\n" * 10000
    result = analyze_python(large)
    assert isinstance(result, list)
