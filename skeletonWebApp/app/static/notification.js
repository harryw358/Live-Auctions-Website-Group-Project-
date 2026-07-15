document.addEventListener("DOMContentLoaded", function(){
    console.log("DOM loaded. running notificvation script......");

    fetch('/getNotifications')
        .then(response => response.json())
        .then(notifications => {
            console.log("recieved notifications", notifications);
            const notificationCount = document.getElementById('notificationCount');
            const notificationList = document.getElementById('notificationList');
            const bellCount = notifications.length;
            notificationCount.textContent = bellCount;
            if (bellCount ===0 ){
                notificationList.innerHTML = '<p class="dropdown-item text-muted">no new notifications</p>';
            } else {
                notificationList.innerHTML = '';
                notifications.forEach((message, index) => {
                    const item = document.createElement('a');
                    item.classList.add('dropdown-item');
                    item.href = '#';
                    item.textContent = message;
                    notificationList.appendChild(item);
                });
            }
            notifications.forEach(message => requestNotification(message));
        })
        .catch(error => console.log("error fetching notifications ", error));
});



function showNotification(notificationMessage) {
    const notification = new Notification("New notification!", {
        body: notificationMessage,
        icon: "https://cdn-icons-png.flaticon.com/512/7579/7579710.png"
    });
}

//default, granted, denied 
console.log("notification permission:" , Notification.permission)

function requestNotification(message) {
    console.log("request notification");
    if (Notification.permission == "granted"){
        showNotification(message);
    } else if (Notification.permission!=="denied") {
        Notification.requestPermission().then(permission => {
            if (permission == "granted"){
                showNotification(message);
            } else {
                console.log("notifications are blocked by the user");
            }
        }).catch(error => {
                console.error("error requesting notification permsision", error);
        });
    } else {
        console.log("notificaitons are denied. enable them in browser settings");
    }
}



