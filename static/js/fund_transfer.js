document.addEventListener("DOMContentLoaded", function () {

    // ==========================================
    // ELEMENTS
    // ==========================================

    const accountSelect =
        document.getElementById("account-select");

    const amountInput =
        document.getElementById("id_amount");

    const availableBalance =
        document.getElementById("available-balance");

    const summaryBalance =
        document.getElementById("summary-balance");

    const summaryAccount =
        document.getElementById("summary-account");

    const summaryAmount =
        document.getElementById("summary-amount");

    const summaryTotal =
        document.getElementById("summary-total");


    // ==========================================
    // FORMAT CURRENCY
    // ==========================================

    function formatCurrency(amount) {

        amount = parseFloat(amount) || 0;

        return "₹" + amount.toFixed(2);

    }


    // ==========================================
    // UPDATE ACCOUNT DETAILS
    // ==========================================

    function updateAccountDetails() {

        if (!accountSelect) {
            return;
        }

        const selectedOption =
            accountSelect.options[
                accountSelect.selectedIndex
            ];

        if (!selectedOption) {
            return;
        }


        const balance =
            parseFloat(
                selectedOption.dataset.balance
            ) || 0;


        const accountName =
            selectedOption.dataset.accountName
            || selectedOption.text;


        // Available balance

        if (availableBalance) {

            availableBalance.innerText =
                formatCurrency(balance);

        }


        // Summary balance

        if (summaryBalance) {

            summaryBalance.innerText =
                formatCurrency(balance);

        }


        // Summary account

        if (summaryAccount) {

            summaryAccount.innerText =
                accountName;

        }


        updateAmountSummary();

    }


    // ==========================================
    // UPDATE AMOUNT
    // ==========================================

    function updateAmountSummary() {

        if (!amountInput) {
            return;
        }

        const amount =
            parseFloat(amountInput.value) || 0;


        if (summaryAmount) {

            summaryAmount.innerText =
                formatCurrency(amount);

        }


        if (summaryTotal) {

            summaryTotal.innerText =
                formatCurrency(amount);

        }

    }


    // ==========================================
    // ACCOUNT CHANGE
    // ==========================================

    if (accountSelect) {

        accountSelect.addEventListener(
            "change",
            updateAccountDetails
        );

    }


    // ==========================================
    // AMOUNT CHANGE
    // ==========================================

    if (amountInput) {

        amountInput.addEventListener(
            "input",
            updateAmountSummary
        );

    }


    // ==========================================
    // QUICK AMOUNT BUTTONS
    // ==========================================

    const quickAmountButtons =
        document.querySelectorAll(
            ".quick-amount"
        );


    quickAmountButtons.forEach(
        function (button) {

            button.addEventListener(
                "click",
                function () {

                    if (!amountInput) {
                        return;
                    }


                    const amount =
                        this.dataset.amount;


                    amountInput.value =
                        amount;


                    amountInput.dispatchEvent(
                        new Event("input", {
                            bubbles: true
                        })
                    );

                }
            );

        }
    );


    // ==========================================
    // INITIAL DATA
    // ==========================================

    updateAccountDetails();

});