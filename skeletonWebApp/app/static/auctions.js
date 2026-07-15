function displayAuctions() {
    fetch('/api/auctions')
        .then(response => response.json())
        .then(auctions => {
            let auctionsDiv = document.getElementById("currentAuctions");
            if (auctions.length == 0) {
                auctionsDiv.innerHTML = "<p>No current auctions</p>";
                return;
            }
            for (let i = 0; i < auctions.length; i++) {
                let auction = auctions[i];
                // formatting correct timezone inspired by this resource https://stackoverflow.com/questions/34819299/calculating-bst-time-from-date-object
                const newEndTime = new Date(auction.endTime.toLocaleString('en-GB', { timeZone: 'Europe/London' }))
                auctionsDiv.innerHTML += `
                    <div class="auctionCard">
                        <img src="${auction.image}" alt="${auction.itemName}">
                        <h2>${auction.itemName}</h2>
                        <p>Price: £${auction.currentPrice}</p>
                        <p>End time: ${newEndTime}</p>
                        <p id="${auction.itemID}"></p>
                        <div class="d-flex justify-content-center" style="gap: 1rem;">
                            <form action="/placebid/${auction.itemID}" method="POST" class="mb-2">
                                <button type="submit" class="btn btn-primary">Place a bid!</button>
                            </form>
                            <form action="/watch/${auction.itemID}" method="POST">
                                <button type="submit" class="btn btn-primary">Watch item</button>
                            </form>
                        </div>
                    </div>
                `;

                // code for countdown inspired by this resource https://www.w3schools.com/howto/howto_js_countdown.asp
                // uses set interval to re run the function every second
                var run = setInterval(function() {
                    // sets end date time for each individual auction
                    var endDate = new Date(auction.endTime).getTime();
                    var today = new Date().getTime();
                    var difference = endDate - today;

                    var days = Math.floor(difference / (1000 * 60 * 60 * 24));
                    var hours = Math.floor((difference % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
                    var minutes = Math.floor((difference % (1000 * 60 * 60)) / (1000 * 60));
                    var seconds = Math.floor((difference % (1000 * 60)) / 1000);

                    if (days==0 && hours==0 && minutes==0){
                        document.getElementById(auction.itemID).innerHTML = "Auction ends in " + seconds + " seconds";
                    }
                    else if (days==0 && hours==0){
                        document.getElementById(auction.itemID).innerHTML = "Auction ends in " + minutes + " minutes, " + seconds + " seconds";
                    }
                    else if (days==0){
                        document.getElementById(auction.itemID).innerHTML = "Auction ends in " + hours + " hours, " + minutes + " minutes, " + seconds + " seconds";
                    }
                    else if (days<=0 && hours<=0 && minutes<=0 && seconds<=0){
                        document.getElementById(auction.itemID).innerHTML = "";
                    }
                    else {
                        document.getElementById(auction.itemID).innerHTML = "Auction ends in " + days + " days, " + hours + " hours, " + minutes + " minutes, " + seconds + " seconds";
                    }
                }, 1000);
            }
        })
        .catch(error => document.getElementById("currentAuctions").innerHTML = "<p>Error</p>")
}

document.addEventListener("DOMContentLoaded", displayAuctions);
