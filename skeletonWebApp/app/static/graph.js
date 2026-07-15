function displayGraph() {
    const labels = graphJson.map(entry => entry.date);
    const data = graphJson.map(entry => entry.income);
    const context = document.getElementById('graph').getContext('2d');

    console.log(graphJson);
    console.log(labels);
    console.log(data);
    new Chart(context, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Company Income',
                data: data,
                fill: true,
                borderColor: 'rgba(75, 192, 192, 1)',
                backgroundColor: 'rgba(75, 192, 192, 0.2)',
                tension: 0.2
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

document.addEventListener("DOMContentLoaded", displayGraph);