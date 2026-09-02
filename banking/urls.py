from django.urls import path

from .views import (
    dashboard_view,
    create_account_view,
    my_accounts_view,
    fund_transfer_view,
    beneficiaries_view,
    add_beneficiary_view,
    view_statement_view,
    cards_view,
    add_card_view,
    verify_card_password_view,
    view_card_view,
    block_card_view,
    activate_card_view,
    profile_view,
    change_password_view,
    settings_view,
    notification_settings_view,
    security_settings_view
)


urlpatterns = [

    path(
        "dashboard/",
        dashboard_view,
        name="dashboard"
    ),

    path(
        "create-account/",
        create_account_view,
        name="create_account"
    ),

    path(
        "my-accounts/",
        my_accounts_view,
        name="my_accounts"
    ),

    path(
        "fund-transfer/",
        fund_transfer_view,
        name="fund_transfer"
    ),

    path(
        "beneficiaries/",
        beneficiaries_view,
        name="beneficiaries"
    ),

    path(
        "beneficiaries/add/",
        add_beneficiary_view,
        name="add_beneficiary"
    ),
    path(
    "view-statement/",
    view_statement_view,
    name="view_statement"),

    path(
    "cards/",
    cards_view,
    name="cards"
),
path(
    "cards/add/",
    add_card_view,
    name="add_card"
),
path(
    "cards/<int:card_id>/verify-password/",
    verify_card_password_view,
    name="verify_card_password"
),
path(
    "cards/<int:card_id>/",
    view_card_view,
    name="view_card"
),
path(
    "cards/<int:card_id>/block/",
    block_card_view,
    name="block_card"
),
path(
    "cards/<int:card_id>/activate/",
    activate_card_view,
    name="activate_card"
),
path(
    "profile/",
    profile_view,
    name="profile"
),
path(
    "change-password/",
    change_password_view,
    name="change_password"
),
path(
    "settings/",
    settings_view,
    name="settings"
),
path(
    "notification-settings/",
    notification_settings_view,
    name="notification_settings"
),
path(
    "security-settings/",
    security_settings_view,
    name="security_settings"
),
]