import types

import pytest

from flake8_obey_import_goat.checker import ImportsChecker


@pytest.fixture(autouse=True)
def reset_forbidden_imports():
    original = ImportsChecker.forbidden_imports
    yield
    ImportsChecker.forbidden_imports = original


def make_options(forbidden_imports):
    return types.SimpleNamespace(forbidden_imports=forbidden_imports)


README_CONFIG = (
    '*: datetime.datetime, stdlib modules should be imported as a module\n'
    '*: typing.Optional, we use T | None instead of Optional[T]\n'
    'users.*: foo.*, users module should not use foo module\n'
    '*.implementation.*: *.domain.*, implementation layer should not use domain layer'
)


def test_readme_config_parses_to_expected_structure():
    ImportsChecker.parse_options(make_options(README_CONFIG))
    assert ImportsChecker.forbidden_imports == {
        '*': [
            ('datetime.datetime', 'stdlib modules should be imported as a module'),
            ('typing.Optional', 'we use T | None instead of Optional[T]'),
        ],
        'users.*': [('foo.*', 'users module should not use foo module')],
        '*.implementation.*': [
            ('*.domain.*', 'implementation layer should not use domain layer'),
        ],
    }


@pytest.mark.parametrize(
    'line, expected_key, expected_importable, expected_comment',
    [
        (
            'orders.*: users.domain, orders must go through the users API, see ADR-12',
            'orders.*',
            'users.domain',
            'orders must go through the users API, see ADR-12',
        ),
        (
            'billing.*: ledger.internal, billing must use the ledger API, not internals',
            'billing.*',
            'ledger.internal',
            'billing must use the ledger API, not internals',
        ),
    ],
)
def test_comma_in_comment(line, expected_key, expected_importable, expected_comment):
    ImportsChecker.parse_options(make_options(line))
    assert ImportsChecker.forbidden_imports == {
        expected_key: [(expected_importable, expected_comment)],
    }


@pytest.mark.parametrize('blank_line', ['', '   '])
def test_blank_line_between_rules(blank_line):
    config = (
        'a.*: b, first rule\n'
        + blank_line + '\n'
        + 'c.*: d, second rule'
    )
    ImportsChecker.parse_options(make_options(config))
    assert ImportsChecker.forbidden_imports == {
        'a.*': [('b', 'first rule')],
        'c.*': [('d', 'second rule')],
    }


def test_colon_space_in_comment():
    line = 'a.*: b, see note: important'
    ImportsChecker.parse_options(make_options(line))
    assert ImportsChecker.forbidden_imports == {
        'a.*': [('b', 'see note: important')],
    }


@pytest.mark.parametrize('empty_value', ['', None])
def test_empty_or_none_option_value(empty_value):
    ImportsChecker.parse_options(make_options(empty_value))
    assert not ImportsChecker.forbidden_imports
