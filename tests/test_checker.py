from types import SimpleNamespace

import pytest

from flake8_obey_import_goat.checker import ImportsChecker


@pytest.fixture(autouse=True)
def reset_forbidden_imports():
    ImportsChecker.forbidden_imports = None
    yield
    ImportsChecker.forbidden_imports = None


def parse_forbidden_imports(raw_value):
    ImportsChecker.parse_options(SimpleNamespace(forbidden_imports=raw_value))
    return ImportsChecker.forbidden_imports


def test_parse_options_readme_example():
    raw_value = (
        '\n*: datetime.datetime, stdlib modules should be imported as a module'
        '\n*: typing.Optional, we use T | None instead of Optional[T]'
        '\nusers.*: foo.*, users module should not use foo module'
        '\n*.implementation.*: *.domain.*, implementation layer should not use domain layer'
    )

    assert parse_forbidden_imports(raw_value) == {
        '*': [
            ('datetime.datetime', 'stdlib modules should be imported as a module'),
            ('typing.Optional', 'we use T | None instead of Optional[T]'),
        ],
        'users.*': [('foo.*', 'users module should not use foo module')],
        '*.implementation.*': [('*.domain.*', 'implementation layer should not use domain layer')],
    }


@pytest.mark.parametrize(
    'raw_value, expected',
    [
        (
            'orders.*: users.domain, orders must go through the users API, see ADR-12',
            {'orders.*': [('users.domain', 'orders must go through the users API, see ADR-12')]},
        ),
        (
            'billing.*: ledger.internal, billing must use the ledger API, not internals',
            {'billing.*': [('ledger.internal', 'billing must use the ledger API, not internals')]},
        ),
    ],
)
def test_parse_options_comma_in_comment(raw_value, expected):
    assert parse_forbidden_imports(raw_value) == expected


@pytest.mark.parametrize(
    'raw_value',
    [
        '\norders.*: users.domain, a\n\nbilling.*: ledger.internal, b',
        '\norders.*: users.domain, a\n    \nbilling.*: ledger.internal, b',
    ],
)
def test_parse_options_skips_blank_lines(raw_value):
    assert parse_forbidden_imports(raw_value) == {
        'orders.*': [('users.domain', 'a')],
        'billing.*': [('ledger.internal', 'b')],
    }


def test_parse_options_colon_in_comment():
    raw_value = 'orders.*: users.domain, see note: orders must go through the users API'

    assert parse_forbidden_imports(raw_value) == {
        'orders.*': [('users.domain', 'see note: orders must go through the users API')],
    }


@pytest.mark.parametrize('raw_value', ['', None])
def test_parse_options_empty_value(raw_value):
    assert parse_forbidden_imports(raw_value) is None
