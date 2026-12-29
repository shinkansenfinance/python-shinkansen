from datetime import datetime, timezone
import uuid


class ShinkansenException(Exception):
    """Base class for Shinkansen exceptions."""

    pass


class FinancialInstitution:
    """A Financial institution with:

    - fin_id_schema: The schema of the financial institution's ID
    - fin_id: The ID of the financial institution
    """

    def __init__(self, fin_id: str, fin_id_schema: str = None) -> None:
        self.fin_id = fin_id
        self.fin_id_schema = fin_id_schema or "SHINKANSEN"

    def __eq__(self, __o: object) -> bool:
        if isinstance(__o, FinancialInstitution):
            return self.fin_id == __o.fin_id and self.fin_id_schema == __o.fin_id_schema
        return False

    def __hash__(self) -> int:
        return hash((self.fin_id, self.fin_id_schema))


class PersonId:
    """A person's ID with:

    - id_schema: The schema of the person's ID
    - id: The ID of the person
    """

    def __init__(self, id_schema: str, id: str) -> None:
        self.id_schema = id_schema
        self.id = id

    def __eq__(self, __o: object) -> bool:
        if isinstance(__o, PersonId):
            return self.id_schema == __o.id_schema and self.id == __o.id
        return False

    def __hash__(self) -> int:
        return hash((self.id_schema, self.id))


class MessageHeader:
    """The header of a shinkansen message with:

    - sender: The financial institution sending the message
    - receiver: The financial institution receiving the message
    - message_id: The ID of the message (UUID string)
    - creation_date: The date the message was created (ISO8601)
    """

    def __init__(
        self,
        sender: FinancialInstitution,
        receiver: FinancialInstitution,
        message_id: str = None,
        creation_date: str = None,
    ) -> None:
        self.sender = sender
        self.receiver = receiver
        self.message_id = message_id or random_uuid()
        self.creation_date = creation_date or now_as_isoformat()

    @classmethod
    def from_json_dict(cls, json_dict: dict):
        return cls(
            sender=FinancialInstitution(
                fin_id_schema=json_dict["sender"]["fin_id_schema"],
                fin_id=json_dict["sender"]["fin_id"],
            ),
            receiver=FinancialInstitution(
                fin_id_schema=json_dict["receiver"]["fin_id_schema"],
                fin_id=json_dict["receiver"]["fin_id"],
            ),
            message_id=json_dict["message_id"],
            creation_date=json_dict["creation_date"],
        )


def random_uuid():
    return str(uuid.uuid4())


def now_as_isoformat():
    return datetime.now(timezone.utc).isoformat()


# Institutions:
SHINKANSEN = FinancialInstitution("SHINKANSEN")

# Account Types:
CURRENT_ACCOUNT = "current_account"
CLABE = "clabe"
CASH_ACCOUNT = "cash_account"
SAVINGS_ACCOUNT = "savings_account"
CCI = "cci"
DEBIT_CARD = "debit_card"
CELL_PHONE = "cell_phone"
ELECTRONIC_DEPOSIT = "electronic_deposit"

ACCOUNT_TYPES = [
    CURRENT_ACCOUNT,
    CASH_ACCOUNT,
    SAVINGS_ACCOUNT,
    CLABE,
    CCI,
    DEBIT_CARD,
    CELL_PHONE,
    ELECTRONIC_DEPOSIT,
]
# Currencies:
CLP = "CLP"
COP = "COP"
MXN = "MXN"
PEN = "PEN"
USD = "USD"

# Payout options:
PAYMENT_RAILS = [
    "default",
    "swift",
    "swift_gpi",
    "swift_go",
    "cl_tef",
    "cl_tef_masiva",
    "cl_batch_credito",
    "cl_batch_debito",
    "cl_lbtr",
    "co_ach_batch",
    "co_ach_transfiya",
    "co_cenit_batch",
    "co_redeban",
    "co_breb",
    "co_pse",
    "co_lbtr",
    "mx_spei",
    "mx_spei_b",
    "mx_spid",
    "mx_batch_domiciliation",
    "mx_batch_payroll",
    "mx_batch_referenced",
    "mx_tef",
    "pe_cce_batch",
    "pe_cce_inmediate",
    "pe_visa_direct",
    "pe_lbtr",
    "cashier_back",
]
PAYMENT_PURPOSE_CATEGORIES = [
    "default",
    "salary_payment",
    "supplier_payment",
    "dividend",
    "confirming",
    "tax_payment",
    "pe_cts",
    "bonus_payment",
    "compensation_payment",
    "holiday_payment",
    "overtime_payment",
    "cash_management_transfer",
    "card_bulk_clearing",
    "credit_card_payment",
    "trade_settlement_payment",
    "debit_card_payment",
    "deliver_against_payment",
    "epayment",
    "fee_collection_and_interest",
    "fee_collection",
    "person_to_person_payment",
    "government_payment",
    "hedging",
    "irrevocable_credit_card_payment",
    "irrevocable_debit_card_payment",
    "intra_company_payment",
    "interest",
    "lockbox_transactions",
    "loan",
    "commercial",
    "consumer",
    "other_payment",
    "pension_payment",
    "represented",
    "reimbursement_received_credit_transfer",
    "receive_against_payment",
    "securities",
    "social_security_benefit",
    "trade",
    "treasury_payment",
    "value_added_tax_payment",
    "with_holding",
    "cash_management_sweep_account",
    "cash_management_top_account",
    "cash_management_zero_balance_account",
    "crossborder_mipayments",
    "foreign_currency_domestic_transfer",
    "cash_in_pre_credit",
    "cash_out_notes_coins",
    "carrier_guarded_wholesale_valuables",
    "saving",
    "profit_sharing_payment",
]
EXECUTION_MODES = [
    "default",
    "immediate",
    "deferred",
]
PO_CONNECTIONS = [
    "default",
    "api",
    "h2h",
]

MAIN_BANKS = {
    "CL": {
        "BANCO_DE_CHILE_CL": "Banco de Chile",
        "BANCO_CONSORCIO_CL": "Banco Consorcio",
        "BANCO_ESTADO_CL": "Banco del Estado",
        "BANCO_RIPLEY_CL": "Banco Ripley",
        "SCOTIABANK_CL": "Scotiabank",
        "SCOTIABANK_AZUL_CL": "Scotiabank Azul",
        "BANCO_FALABELLA_CL": "Banco Falabella",
        "BANCO_BICE_CL": "Banco BICE",
        "HSBC_CL": "HSBC",
        "BANCO_INTERNACIONAL_CL": "Banco Internacional",
        "BANCO_ITAU_CL": "Banco Itau",
        "BANCO_SANTANDER_CL": "Banco Santander",
        "BANCO_SECURITY_CL": "Banco Security",
        "BCI_CL": "Bci",
        "COOPEUCH_CL": "Coopeuch",
        "JP_MORGAN_CL": "JP Morgan",
        "TENPO_CL": "Tenpo",
        "PREPAGO_LOS_HEROES_CL": "Prepago Los Héroes",
        "TAPP_CL": "Tapp Caja Los Andes",
        "MERCADO_PAGO_CL": "Mercado Pago",
        "COPEC_PAY_CL": "Copec",
        "GLOBAL_66_CL": "Global 66",
        "HAULMER_PREPAGO_CL": "Haulmer Prepago",
        "LA_POLAR_PREPAGO_CL": "La Polar",
        "SUMUP_PREPAGO_CL": "Sumup Prepago",
        "TRANSBANK_CL": "Transbank",
        "TRICOT_PREPAGO_CL": "Tricot Prepago",
        "PREX_CL": "Prex",
        "FINTUAL_CL": "Fintual",
        "BANCO_TANNER_CL": "Tanner Banco Digital",
        "TENPO_BANK_CL": "Tenpo Bank Chile",
        "BANCO_BTG_PACTUAL_CL": "Banco BTG Pactual",
        "METRO_MUV_CL": "Metro MUV",
        "FINTOC_PAGOS_CL": "Fintoc Pagos",
    },
    "MX": {
        "FONDO_FIRA_MX": "Fondo Fira",
        "TRANSFER_MX": "Transfer",
        "DONDE_MX": "Donde",
        "ASP_INTEGRA_OPC_MX": "Asp Integra Opc",
        "BARCLAYS_MX": "Barclays",
        "REFORMA_MX": "Reforma",
        "SHINHAN_MX": "Shinhan",
        "INDEVAL_MX": "Indeval",
        "LIBERTAD_MX": "Libertad",
        "AZTECA2_MX": "Azteca2",
        "CREDICAPITAL_MX": "Credicapital",
        "BAJIO_MX": "Bajio",
        "VE_POR_MAS_MX": "Ve Por Mas",
        "CODI_VALIDA_MX": "Codi Valida",
        "SANTANDER_MX": "Santander",
        "PROFUTURO_MX": "Profuturo",
        "BANAMEX2_MX": "Banamex2",
        "INMOBILIARIO_MX": "Inmobiliario",
        "FOMPED_MX": "Fomped",
        "NU_MEXICO_MX": "Nu Mexico",
        "STP_MX": "Stp",
        "KUSPIT_MX": "Kuspit",
        "HSBC2_MX": "Hsbc2",
        "GBM_MX": "Gbm",
        "BANORTE2_MX": "Banorte2",
        "BMONEX_MX": "Bmonex",
        "VOLKSWAGEN_MX": "Volkswagen",
        "NVIO_MX": "Nvio",
        "INVERCAP_MX": "Invercap",
        "ACTINVER_MX": "Actinver",
        "VECTOR_MX": "Vector",
        "ALTERNATIVOS_MX": "Alternativos",
        "INVEX_MX": "Invex",
        "FINAMEX_MX": "Finamex",
        "MUFG_MX": "Mufg",
        "MIFEL_MX": "Mifel",
        "CRISTOBAL_COLON_MX": "Cristobal Colon",
        "MULTIVA_BANCO_MX": "Multiva Banco",
        "VALMEX_MX": "Valmex",
        "ABC_CAPITAL_MX": "Abc Capital",
        "AZTECA_MX": "Azteca",
        "BANXICO_MX": "Banxico",
        "VALUE_MX": "Value",
        "SABADELL_MX": "Sabadell",
        "COMPARTAMOS_MX": "Compartamos",
        "CI_BOLSA_MX": "Ci Bolsa",
        "BABIEN_MX": "Babien",
        "BBASE_MX": "Bbase",
        "CAJA_POP_MEXICA_MX": "Caja Pop Mexica",
        "TESORED_MX": "Tesored",
        "MASARI_MX": "Masari",
        "MONEXCB_MX": "Monexcb",
        "PAGATODO_MX": "Pagatodo",
        "HIPOTECARIA_FED_MX": "Hipotecaria Fed",
        "INTERCAM_BANCO_MX": "Intercam Banco",
        "AFIRME_MX": "Afirme",
        "BBVA_MEXICO_MX": "Bbva Mexico",
        "CB_INTERCAM_MX": "Cb Intercam",
        "SANTANDER2_MX": "Santander2",
        "FINCOMUN_MX": "Fincomun",
        "UNAGRA_MX": "Unagra",
        "INBURSA_MX": "Inbursa",
        "CAJA_TELEFONIST_MX": "Caja Telefonist",
        "AUTOFIN_MX": "Autofin",
        "BANCOMEXT_MX": "Bancomext",
        "BANOBRAS_MX": "Banobras",
        "BANJERCITO_MX": "Banjercito",
        "NAFIN_MX": "Nafin",
        "BANAMEX_MX": "Banamex",
        "HSBC_MX": "Hsbc",
        "SCOTIABANK_MX": "Scotiabank",
        "BANREGIO_MX": "Banregio",
        "BANSI_MX": "Bansi",
        "BANORTE_MX": "Banorte",
        "BANK_OF_AMERICA_MX": "Bank Of America",
        "JP_MORGAN_MX": "Jp Morgan",
        "CBM_BANCO_MX": "CBM BANCO (CITI México)",
        "BANCOPPEL_MX": "Bancoppel",
        "CONSUBANCO_MX": "Consubanco",
        "CIBANCO_MX": "Cibanco",
        "BANKAOOL_MX": "Bankaool",
        "BANCREA_MX": "Bancrea",
        "BANCO_COVALTO_MX": "Banco Covalto",
        "ICBC_MX": "Icbc",
        "MIZUHO_BANK_MX": "Mizuho Bank",
        "BANK_OF_CHINA_MX": "Bank Of China",
        "BANCO_S3_MX": "Banco S3",
        "REVOLUT_BANK_MX": "Revolut Bank",
        "ALTOR_MX": "Altor",
        "ARCUS_MX": "Arcus",
        "FONDEADORA_MX": "Fondeadora",
        "CLS_MX": "Cls",
        "KLAR_MX": "Klar",
        "CUENCA_MX": "Cuenca",
        "MERCADO_PAGO_MX": "Mercado Pago",
        "SPIN_OXXO_MX": "Spin By Oxxo",
        "DEP_PAGDIG_MX": "Dep Y Pag Dig",
        "MEX_PAGO_MX": "Mex Pago",
        "COOPDESARROLLO_MX": "Coopdesarrollo",
        "HEY_BANCO_MX": "Hey Banco",
        "ALBO_MX": "Albo",
        "PPBALANCE_MX": "Ppbalancemx",
        "CREDICLUB_MX": "Crediclub",
        "CARTERA_DIGITAL_MX": "Cartera Digital",
        "TRANSFER_DIRECT_MX": "Transfer Direct",
        "SWAP_MX": "Swap",
        "PEIBO_MX": "Peibo",
        "FINCO_PAY_MX": "Finco Pay",
        "FINTOC_MX": "Fintoc",
        "BBVA_BANCOMER_MX": "Bbva Bancomer",
    },
    "CO": {
        "MOVII_CO": "Movii",
        "BANCO_GNB_SUDAMERIS_CO": "Banco Gnb Sudameris",
        "BANCAMIA_CO": "Bancamia",
        "BANCO_ITAU_CORPBANCA_CO": "Banco Itau Corpbanca",
        "BANCO_AV_VILLAS_CO": "Banco Av Villas",
        "BANCO_DE_BOGOTA_CO": "Banco De Bogota",
        "BANCOLDEX_CO": "Bancoldex",
        "MIBANCO_CO": "Mibanco",
        "BANCO_CREDIFINANCIERA_CO": "Banco Credifinanciera",
        "BANCO_FINANDINA_CO": "Banco Finandina",
        "BANCO_ITAU_CO": "Banco Itau",
        "BANCO_SANTANDER_DE_NEGOCIOS_CO": "Banco Santander De Negocios",
        "BANCO_FALABELLA_CO": "Banco Falabella",
        "CFA_FINANCIERA_ANTIOQUIA_CO": "Cfa Financiera Antioquia",
        "DAVIPLATA_CO": "Daviplata",
        "BANCO_PROCREDIT_CO": "Banco Procredit",
        "BANCO_AGRARIO_CO": "Banco Agrario",
        "BANCOOMEVA_CO": "Bancoomeva",
        "BANCO_POPULAR_CO": "Banco Popular",
        "NEQUI_CO": "Nequi",
        "LULO_BANK_CO": "Lulo Bank",
        "BANCO_W_CO": "Banco W",
        "CITIBANK_COLOMBIA_CO": "Citibank Colombia",
        "RAPPIPAY_DAVIPLATA_CO": "Rappipay Daviplata",
        "RAPPIPAY_CO": "Rappipay",
        "COOFINEP_CO": "Coofinep",
        "BANCO_DE_OCCIDENTE_CO": "Banco De Occidente",
        "BANCO_MUNDO_MUJER_CO": "Banco Mundo Mujer",
        "BANCO_CAJA_SOCIAL_CO": "Banco Caja Social",
        "FINANCIERA_JURISCOOOP_CO": "Financiera Juriscooop",
        "JP_MORGAN_CO": "Jp Morgan",
        "BANCO_BGT_PACTUAL_CO": "Banco Bgt Pactual",
        "BANCO_UNION_CO": "Banco Union",
        "COLTEFINANCIERA_CO": "Coltefinanciera",
        "DAVIVIENDA_CO": "Davivienda",
        "BANCOLOMBIA_CO": "Bancolombia",
        "POWWI_CO": "Powwi",
        "IRIS_CO": "Iris",
        "PIBANK_CO": "Pibank",
        "BBVA_CO": "Bbva",
        "CONFIAR_CO": "Confiar",
        "COTRAFA_ENTIDAD_FINANCIERA_CO": "Cotrafa Entidad Financiera",
        "BANCO_SERFINANZA_CO": "Banco Serfinanza",
        "BANCO_COOPERATIVO_COOPCENTRAL_CO": "Banco Cooperativo Coopcentral",
        "UALA_CO": "Uala",
        "BANCO_PICHINCHA_CO": "Banco Pichincha",
        "SCOTIABANK_COLPATRIA_CO": "Scotiabank Colpatria",
        "JFK_COOPERATIVA_FINANCIERA_CO": "Jfk Cooperativa Financiera",
        "COINK_CO": "Coink",
        "GLOBAL66_CO": "Global66",
        "BOLD_CF_CO": "Bold Cf",
        "SANTANDER_CONSUMER_CO": "Santander Consumer",
        "NU_CO": "Nu",
        "DALE_CO": "Dale",
        "DING_TECNIPAGOS_CO": "Ding Tecnipagos",
    },
    "PE": {
        "BANCO_DE_LA_NACION_PE": "Banco de la Nación",
        "BANCO_DE_CREDITO_PE": "Banco de Crédito del Perú",
        "INTERBANK_PE": "Interbank",
        "CITIBANK_PE": "Citibank Perú S.A.",
        "SCOTIABANK_PE": "Scotiabank Perú S.A.A.",
        "BBVA_CONTINENTAL_PE": "BBVA Continental Perú",
        "BANCO_DE_COMERCIO_PE": "Banco de Comercio",
        "BANCO_PICHINCHA_PE": "Banco Pichincha",
        "BANCO_INTERAMERICANO_PE": "Banco Interamericano de Finanzas",
        "CREDISCOTIA_PE": "Crediscotia Financiera S.A.",
        "BANCO_GNB_PE": "Banco GNB Perú",
        "BANCO_RIPLEY_PE": "Banco Ripley",
        "BANCO_SANTANDER_PE": "Banco Santander Perú",
        "ICBC_BANK_PE": "ICBC Perú Bank",
        "CMAC_TRUJILLO_PE": "CMAC Trujillo",
        "CMAC_AREQUIPA_PE": "CMAC Arequipa",
        "CMAC_SULLANA_PE": "CMAC Sullana",
        "CAJA_METROPOLITANA_PE": "Caja Metropolitana",
        "CMAC_CUSCO_PE": "CMAC Cusco",
        "CMAC_HUANCAYO_PE": "CMAC Huancayo",
        "CMAC_ICA_PE": "CMAC ICA",
        "CMAC_TACNA_PE": "CMAC Tacna",
        "MI_BANCO_PE": "Mi Banco",
        "BANCO_FALABELLA_PE": "Banco Falabella Perú S.A.",
        "BANCO_COMPARTAMOS_PE": "Banco Compartamos",
        "GMONEY_PE": "G-Money S.A.",
        "ALFIN_BANCO_PE": "Alfin Banco",
        "LIGO_PE": "Ligo",
    },
    "US": {
        "ALLIANT_CREDIT_UNION_US": "Alliant Credit Union",
        "BANCO_DE_BOGOTA_US": "Banco de Bogotá (Miami Agency)",
        "BANCO_NACION_ARGENTINA_US": "Banco de la Nación Argentina",
        "BANK_OF_AMERICA_CHARLOTTE_US": "Bank of America, N.A. (Charlotte)",
        "BANK_OF_AMERICA_DALLAS_US": "Bank of America, N.A. (Dallas)",
        "BANK_OF_AMERICA_HENRICO_US": "Bank of America, N.A. (Henrico)",
        "BANK_OF_AMERICA_US": "Bank of America, N.A.",
        "BANK_OF_NEW_YORK_PITTSBURGH_US": "Bank of New York Mellon (Pittsburgh)",
        "BANK_OF_NEW_YORK_US": "Bank of New York Mellon",
        "BCI_MIAMI_US": "BCI Miami Branch",
        "BETHPAGE_FCU_US": "Bethpage Federal Credit Union",
        "BMO_HARRIS_BANK_LEGACY_US": "BMO Harris Bank (legacy)",
        "BMO_HARRIS_BANK_US": "BMO Bank, N.A.",
        "BRADESCO_BANK_US": "Bradesco Bank",
        "CAPITAL_ONE_GLEN_ALLEN_US": "Capital One, N.A. (Glen Allen)",
        "CAPITAL_ONE_NEW_ORLEANS_US": "Capital One, N.A. (New Orleans)",
        "CAPITAL_ONE_US": "Capital One, N.A.",
        "CHOICE_FINANCIAL_GROUP_US": "Choice Financial Group",
        "CITIZENS_BANK_PHILADELPHIA_US": "Citizens Bank (Philadelphia)",
        "CITIZENS_BANK_US": "Citizens Bank",
        "CITY_BANK_DORAL_US": "Citibank, N.A. (Doral)",
        "CITY_BANK_NEW_CASTLE_US": "Citibank, N.A. (New Castle)",
        "CITY_BANK_US": "Citibank, N.A.",
        "CITY_NATIONAL_BANK_FL_US": "City National Bank of Florida",
        "COLUMN_NA_BREX_US": "Column N.A. (Brex)",
        "COLUMN_NA_WISE_US": "Column N.A. (Wise)",
        "COMERICA_BANK_US": "Comerica Bank",
        "COMMUNITY_FEDERAL_SAVINGS_US": "Community Federal Savings Bank",
        "DEUTSCHE_BANK_US": "Deutsche Bank Trust Co. Americas",
        "FIFTH_THIRD_BANK_US": "Fifth Third Bank",
        "GOLDMAN_SACHS_BANK_NEW_YORK_US": "Goldman Sachs Bank USA (New York)",
        "GOLDMAN_SACHS_BANK_US": "Goldman Sachs Bank USA",
        "HELM_BANK_US": "Helm Bank USA",
        "HSBC_BANK_US": "HSBC Bank USA, N.A.",
        "HUNTINGTON_NATIONAL_BANK_US": "Huntington National Bank",
        "JP_MORGAN_CHICAGO_US": "JPMorgan Chase Bank, N.A. (Chicago)",
        "JP_MORGAN_SALT_LAKE_CITY_US": "JPMorgan Chase Bank, N.A. (Salt Lake City)",
        "JP_MORGAN_TEXAS_US": "JPMorgan Chase Bank, N.A. (Texas)",
        "JP_MORGAN_US": "JPMorgan Chase Bank, N.A.",
        "KEY_BANK_ALBANY_US": "KeyBank National Association (Albany)",
        "KEY_BANK_US": "KeyBank",
        "LAKE_FOREST_BANK_US": "Lake Forest Bank & Trust Company, N.A.",
        "MECHANICS_BANK_US": "Mechanics Bank",
        "MIDDLESEX_FEDERAL_SAVINGS_US": "Middlesex Federal Savings, F.A.",
        "M_T_BANK_US": "M&T Bank",
        "MUFG_BANK_US": "MUFG Bank, Ltd.",
        "NAVY_FEDERAL_CREDIT_UNION_US": "Navy Federal Credit Union",
        "NORTHERN_TRUST_US": "Northern Trust",
        "PNC_BANK_CHERRY_HILL_US": "PNC Bank, N.A. (Cherry Hill)",
        "PNC_BANK_CLEVELAND_US": "PNC Bank, N.A. (Cleveland)",
        "PNC_BANK_PHILADELPHIA_US": "PNC Bank, N.A. (Philadelphia)",
        "PNC_BANK_US": "PNC Bank, N.A.",
        "PONY_EXPRESS_BANK_US": "Pony Express Bank",
        "REGIONS_BANK_US": "Regions Bank",
        "SCHOOLS_FIRST_FCU_US": "SchoolsFirst FCU",
        "SILICON_VALLEY_BANK_US": "Silicon Valley Bank",
        "STANDARD_CHARTERED_BANK_US": "Standard Chartered Bank",
        "STATE_STREET_BANK_US": "State Street Bank & Trust",
        "STELLAR_BANK_US": "Stellar Bank",
        "SUMITOMO_MITSUI_BANK_US": "Sumitomo Mitsui Banking Corporation",
        "TD_BANK_HAVERHILL_US": "TD Bank, N.A. (Haverhill)",
        "TD_BANK_PHILADELPHIA_US": "TD Bank, N.A. (Philadelphia)",
        "TOMPKINS_TRUST_US": "Tompkins Trust Company",
        "TRUIST_BANK_US": "Truist Bank",
        "TRUIST_HYATTSVILLE_US": "Truist Bank (Hyattsville)",
        "TRUIST_RICHMOND_US": "Truist Bank (Richmond)",
        "UMB_BANK_US": "UMB Bank, N.A.",
        "US_BANK_CINCINNATI_US": "U.S. Bank, N.A. (Cincinnati)",
        "US_BANK_SEATTLE_US": "U.S. Bank, N.A. (Seattle)",
        "US_BANK_US": "U.S. Bank, N.A.",
        "WELLS_FARGO_NY_US": "Wells Fargo Bank (NY)",
        "WELLS_FARGO_TX_US": "Wells Fargo Bank, N.A. (TX)",
        "WELLS_FARGO_US": "Wells Fargo Bank, N.A.",
    },
}

SHINKANSEN_API_V1_BASE_URL = "https://api.shinkansen.finance/v1"
