from django.urls import path
from . import views

urlpatterns = [

    path(
        "transaction-history/",
        views.transaction_history,
        name="transaction_history"
    ),
    path(
        'deposit/',
        views.deposit,
        name='deposit'
    ),
    path(
        'withdraw/',
        views.withdraw,
        name='withdraw'
    ),

    path(
        'bill-payment/',
        views.bill_payment,
        name='bill_payment'
    ),
    
]