$('#showWinningBids').on('click', function(){
    $.ajax({
        url: '/api/bids',
        type: 'GET',
        data: {winning: 'true'},
        success: function(response){
            console.log(response);
        }
    });
});

$('#showPendingBids').on('click', function(){
    $.ajax({
        url: '/api/bids',
        type: 'GET',
        data: {winning: 'false'},
        success: function(response){
            console.log(response);
        }
    });
});

function displayBids(winning = "false") {
    fetch(`/api/bids?winning=${winning}`)
        .then(response => response.json())
        .then(bids => {
            let bidsDiv = document.getElementById("myBids");
            bidsDiv.innerHTML = "";
            if (bids.length == 0) {
                bidsDiv.innerHTML = "<p>No bids</p>";
                return;
            }

            let container = document.createElement("div");
            container.className = "row";

            bids.forEach(bid => {
                // formatting correct timezone inspired by this resource https://stackoverflow.com/questions/34819299/calculating-bst-time-from-date-object
                const newEndTime = new Date(bid.endTime.toLocaleString('en-GB', { timeZone: 'Europe/London' }))
                const newBidTime = new Date(bid.bidTime.toLocaleString('en-GB', { timeZone: 'Europe/London' }))
                container.innerHTML += `
                    <div class="col-md-4 mb-3">
                        <div class="bidCard p-3">
                            <img src="${bid.image}" class="img-fluid" alt="${bid.itemName}">
                            <h2 class="h5 mt-2">${bid.itemName}</h2>
                            <p>Price: £${bid.price}</p>
                            <p>Bid time: ${newBidTime}</p>
                            <p>End time: ${newEndTime}</p>
                            ${bid.paid == false && winning === "true"
                                ? `<a href="/card/${bid.itemID}" class="btn btn-primary mt-2">Proceed to Payment</a>` 
                                : ""}
                            ${bid.paid == true && winning === "true"
                                ? '<p><strong>Payment for this item was successful!</strong></p>'
                                : ""}
                        </div>
                    </div>
                `;
            });

            bidsDiv.appendChild(container);
        })
        .catch(error => {
            document.getElementById("myBids").innerHTML = "<p class='text-center'>Error</p>";
        });
}


document.addEventListener("DOMContentLoaded", function() {
    document.getElementById("showPendingBids").addEventListener("click", () => displayBids("false"));
    document.getElementById("showWinningBids").addEventListener("click", () => displayBids("true"));});