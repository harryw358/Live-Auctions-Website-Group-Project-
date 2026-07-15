const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
function toggleTimeSelectors(day) {
    const checkbox = document.getElementById('available' + day);
    const startTimeInput = document.querySelector(`[name="availabilityStartTime${day}"]`);
    const endTimeInput = document.querySelector(`[name="availabilityEndTime${day}"]`);
    if (!checkbox.checked){
        startTimeInput.disabled = false;
        endTimeInput.disabled = false;
    } else {
        startTimeInput.value = "";
        endTimeInput.value = "";
        startTimeInput.disabled = true;
        endTimeInput.disabled = true;
    }
}

function toggleHolidayMode(){
    const holidayModeCheckBox = document.getElementById('holidayMode');
    const isHolidayMode = holidayModeCheckBox.checked;
    console.log("Holiday Mode checked:", isHolidayMode);
    holidayModeCheckBox.value = isHolidayMode ? 'True' : 'False';

    days.forEach(day => {
        const checkbox = document.getElementById('available' + day);
        const startTimeInput = document.querySelector(`[name="availabilityStartTime${day}"]`);
        const endTimeInput = document.querySelector(`[name="availabilityEndTime${day}"]`);
        checkbox.checked = isHolidayMode;
        checkbox.disabled = isHolidayMode;
        if (isHolidayMode) {
            startTimeInput.value = "";
            endTimeInput.value = "";
            startTimeInput.disabled = true;
            endTimeInput.disabled = true;
        } else {
            checkbox.checked = false;
            checkbox.value = "true";
            startTimeInput.disabled = false;
            endTimeInput.disabled = false;
        }
    });

}   


function setTimeLimits (day){ 
    console.log("SETTING TIME LIMITS");
    const startTimeInput = document.querySelector(`[name="availabilityStartTime${day}"]`);
    const endTimeInput = document.querySelector(`[name="availabilityEndTime${day}"]`);
    const minTime = "08:00";
    const maxTime = "20:00";

    if (startTimeInput && endTimeInput){
        startTimeInput.setAttribute('min', minTime);
        startTimeInput.setAttribute('max', maxTime);
        endTimeInput.setAttribute('min', minTime);
        endTimeInput.setAttribute('max', maxTime);

        startTimeInput.addEventListener("input", function() {
            startTime = this.value;  
            if (this.value < minTime) this.value = minTime;
            if (this.value > maxTime) this.value = maxTime;

            if (endTimeInput.value && this.value >= endTimeInput.value) {
                alert("end time must be after start time !");
                this.value = "";
            }

            // code inspired by this resource https://helpdesk.castoredc.com/date-and-time-difference-templates/calculate-time-difference-between-two-time-fields#:~:text=Calculate%20the%20time%20difference%20in%20hours%20and%20minutes%20with%3A&text=%7Btime1%7D%22.-,split(%22%3A%22)%3B%20var%20splitted2%20%3D%20%22%7Btime2,'m')%3B%20hours%20%3D%20Math.
            console.log("time difference:")
            var start = startTimeInput.value.split(":")
            var end = endTimeInput.value.split(":")
            start = start[0] + start[1]
            end = end[0] + end[1]
            var difference = end - start
            if (difference<100){
                alert("minimum duration allowed is 1 hour!");
                startTimeInput.value = "";
                endTimeInput.value = "";
            }
        });

        endTimeInput.addEventListener("input", function () {
            endTime = this.value;
            if (this.value < minTime) this.value = minTime;
            if (this.value > maxTime) this.value = maxTime;


            if (startTimeInput.value && startTimeInput.value >= this.value) {
                alert("start time must be before end time!");
                this.value = "";
            }
            console.log("time difference:")
            var start = startTimeInput.value.split(":")
            var end = endTimeInput.value.split(":")
            start = start[0] + start[1]
            end = end[0] + end[1]
            var difference = end - start
            if (difference<100){
                alert("minimum duration allowed is 1 hour!");
                startTimeInput.value = "";
                endTimeInput.value = "";
            }
        });
    }      
}

document.addEventListener("DOMContentLoaded", function() {
    console.log("DOM fully lodaded");
    const holidayModeCheckBox = document.getElementById('holidayMode');
    if(holidayModeCheckBox) {
        holidayModeCheckBox.addEventListener("change", toggleHolidayMode);
    } 
    days.forEach(day => {
        setTimeLimits(day);
        const dayCheckbox = document.getElementById('available' + day);
        if (dayCheckbox) {
            dayCheckbox.addEventListener('change', function() {
                toggleTimeSelectors(day);
            });
        }
    });
    toggleHolidayMode();
});
document.getElementById('holidayMode').addEventListener('change', toggleHolidayMode);
days.forEach(day => {
    document.getElementById('available' + day).addEventListener('change', function() {
        toggleTimeSelectors(day);
    });
});