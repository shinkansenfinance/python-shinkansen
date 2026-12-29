import pytest
from shinkansen import common


@pytest.mark.parametrize("country", ["CL", "MX", "CO", "PE", "US"])
def test_main_banks_ids_match_their_country(country):
    banks = common.MAIN_BANKS[country]
    assert banks
    assert all(fin_id.endswith(f"_{country}") for fin_id in banks)
    assert all(name.strip() for name in banks.values())


def test_account_types_include_the_ones_used_outside_chile():
    assert {
        common.CLABE,
        common.CCI,
        common.DEBIT_CARD,
        common.CELL_PHONE,
        common.ELECTRONIC_DEPOSIT,
    } <= set(common.ACCOUNT_TYPES)


@pytest.mark.parametrize(
    "options",
    [
        common.PAYMENT_RAILS,
        common.PAYMENT_PURPOSE_CATEGORIES,
        common.EXECUTION_MODES,
        common.PO_CONNECTIONS,
    ],
)
def test_payout_options_include_the_default_of_a_transaction(options):
    assert "default" in options
    assert len(options) == len(set(options))
