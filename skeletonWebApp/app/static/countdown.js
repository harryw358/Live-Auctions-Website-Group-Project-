// function that can be called within set interval to auto update the countdown of an auction item
function countdown(itemID, endTime) {
    console.log("calling countdown");
    // adds on an hour for bst
    var endDate = new Date(endTime).getTime() + (60*60*1000);
    var today = new Date().getTime();
    var difference = endDate - today;

    var days = Math.floor(difference / (1000 * 60 * 60 * 24));
    var hours = Math.floor((difference % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
    var minutes = Math.floor((difference % (1000 * 60 * 60)) / (1000 * 60));
    var seconds = Math.floor((difference % (1000 * 60)) / 1000);

    if (days==0 && hours==0 && minutes==0){
        document.getElementById(itemID).innerHTML = "Auction ends in " + seconds + " seconds";
    }
    else if (days==0 && hours==0){
        document.getElementById(itemID).innerHTML = "Auction ends in " + minutes + " minutes, " + seconds + " seconds";
    }
    else if (days==0){
        document.getElementById(itemID).innerHTML = "Auction ends in " + hours + " hours, " + minutes + " minutes, " + seconds + " seconds";
    }
    else if (days<=0 && hours<=0 && minutes<=0 && seconds<=0){
        document.getElementById(itemID).innerHTML = "";
    }
    else {
        document.getElementById(itemID).innerHTML = "Auction ends in " + days + " days, " + hours + " hours, " + minutes + " minutes, " + seconds + " seconds";
    }
}