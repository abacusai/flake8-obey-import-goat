import argparse

import pytest

from flake8_obey_import_goat.checker import ImportsChecker


@pytest.fixture(autouse=True)
def reset_forbidden_imports():
    ImportsChecker.forbidden_imports = None
    yield
    ImportsChecker.forbidden_imports = None


def _parse(forbidden_imports_str):
    ns = argparse.Namespace(forbidden_imports=forbidden_imports_str)
    ImportsChecker.parse_options(ns)


class TestParseOptionsRegression:
    def test_readme_example(self):
        """README example config: 4 rules, two under '*' — regression guard."""
        config = (
            '*: os, do not use os\n'
            '*: sys, do not use sys\n'
            'orders.*: users.domain, use the users API\n'
            'billing.*: ledger.internal, billing must use ledger\n'
        )
        _parse(config)
        fi = ImportsChecker.forbidden_imports
        assert fi is not None
        assert ('os', 'do not use os') in fi['*']
        assert ('sys', 'do not use sys') in fi['*']
        assert ('users.domain', 'use the users API') in fi['orders.*']
        assert ('ledger.internal', 'billing must use ledger') in fi['billing.*']


class TestCaseA:
    def test_comment_with_comma(self):
        """Case A: comment contains ', ' — must not raise ValueError."""
        config = 'orders.*: users.domain, orders must go through the users API, see ADR-12\n'
        _parse(config)
        fi = ImportsChecker.forbidden_imports
        assert fi['orders.*'] == [('users.domain', 'orders must go through the users API, see ADR-12')]

    def test_billing_comment_with_comma(self):
        """Case A second example."""
        config = 'billing.*: ledger.internal, billing must use the ledger API, not internals\n'
        _parse(config)
        fi = ImportsChecker.forbidden_imports
        assert fi['billing.*'] == [('ledger.internal', 'billing must use the ledger API, not internals')]


class TestCaseB:
    def test_empty_line_between_rules(self):
        """Case B: blank line between rules — must not raise, both rules parsed."""
        config = 'orders.*: users.domain, use users API\n\nbilling.*: ledger.internal, use ledger\n'
        _parse(config)
        fi = ImportsChecker.forbidden_imports
        assert ('users.domain', 'use users API') in fi['orders.*']
        assert ('ledger.internal', 'use ledger') in fi['billing.*']

    def test_whitespace_only_line_between_rules(self):
        """Case B: whitespace-only line between rules — must not raise, both rules parsed."""
        config = 'orders.*: users.domain, use users API\n   \nbilling.*: ledger.internal, use ledger\n'
        _parse(config)
        fi = ImportsChecker.forbidden_imports
        assert ('users.domain', 'use users API') in fi['orders.*']
        assert ('ledger.internal', 'use ledger') in fi['billing.*']


class TestCaseC:
    def test_comment_with_colon(self):
        """Case C: comment contains ': ' — must not raise, colon kept in comment."""
        config = 'orders.*: users.domain.*, see note: important\n'
        _parse(config)
        fi = ImportsChecker.forbidden_imports
        assert fi['orders.*'] == [('users.domain.*', 'see note: important')]


class TestEdgeCases:
    def test_empty_string(self):
        """Empty string option — no crash, forbidden_imports stays None."""
        _parse('')
        assert ImportsChecker.forbidden_imports is None

    def test_none_option(self):
        """None option — no crash, forbidden_imports stays None."""
        _parse(None)
        assert ImportsChecker.forbidden_imports is None
