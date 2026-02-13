from renderdag._pad import pad_lines


def test_pad_lines_no_padding_needed():
    s = "a\nb\n"
    for i in range(3):
        result = list(pad_lines(s.split("\n"), i))
        assert result == ["a", "b", ""]


def test_pad_lines_padding_3():
    s = "a\nb\n"
    result = list(pad_lines(s.split("\n"), 3))
    assert result == ["a", "b", ""]


def test_pad_lines_padding_5():
    s = "a\nb\n"
    result = list(pad_lines(s.split("\n"), 5))
    assert result == ["a", "b", "", "", ""]
