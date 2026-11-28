/**
 * Tree Plantation and Monitoring System
 * Dynamic Chart.js Analytics Visualization
 */

document.addEventListener('DOMContentLoaded', () => {
    // Only initialize if chart canvases exist on page
    const monthlyCanvas = document.getElementById('monthlyPlantationChart');
    if (!monthlyCanvas) return;

    fetch('/api/dashboard/charts')
        .then(response => {
            if (!response.ok) throw new Error('Network error loading charts');
            return response.json();
        })
        .then(data => {
            if (!data.success) {
                console.error('Failed to load chart metrics:', data.error);
                return;
            }

            renderMonthlyChart(data.monthly);
            renderHealthChart(data.health);
            renderGrowthChart(data.growth);
            renderLocationChart(data.locations);
        })
        .catch(err => {
            console.error('Error fetching dashboard chart data:', err);
        });
});

/**
 * 1. Monthly Plantation Statistics (Bar Chart)
 */
function renderMonthlyChart(monthly) {
    const ctx = document.getElementById('monthlyPlantationChart');
    if (!ctx) return;

    const labels = (monthly && monthly.labels.length > 0) ? monthly.labels : ['No Data'];
    const values = (monthly && monthly.data.length > 0) ? monthly.data : [0];

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Trees Planted',
                data: values,
                backgroundColor: '#166534',
                hoverBackgroundColor: '#14532d',
                borderRadius: 6,
                borderSkipped: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (ctx) => ` ${ctx.raw} trees planted`
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { precision: 0 },
                    grid: { color: '#f1f5f9' }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

/**
 * 2. Tree Health Distribution (Doughnut Chart)
 */
function renderHealthChart(health) {
    const ctx = document.getElementById('healthDistributionChart');
    if (!ctx) return;

    const labels = (health && health.labels.length > 0) ? health.labels : ['Healthy', 'Needs Attention', 'Critical', 'Dead'];
    const values = (health && health.data.length > 0) ? health.data : [1, 0, 0, 0];

    // Status to color mapping
    const colorMap = {
        'Healthy': '#22c55e',
        'Needs Attention': '#eab308',
        'Critical': '#ef4444',
        'Dead': '#64748b'
    };

    const backgroundColors = labels.map(status => colorMap[status] || '#166534');

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: backgroundColors,
                borderWidth: 2,
                borderColor: '#ffffff',
                hoverOffset: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '68%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        boxWidth: 12,
                        padding: 14,
                        font: { size: 12 }
                    }
                }
            }
        }
    });
}

/**
 * 3. Tree Growth Progress (Initial vs Current Height by Species)
 */
function renderGrowthChart(growth) {
    const ctx = document.getElementById('growthProgressChart');
    if (!ctx) return;

    const labels = (growth && growth.labels.length > 0) ? growth.labels : ['No Data'];
    const initialHeights = (growth && growth.initial.length > 0) ? growth.initial : [0];
    const currentHeights = (growth && growth.current.length > 0) ? growth.current : [0];

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Initial Height (m)',
                    data: initialHeights,
                    backgroundColor: '#86efac',
                    borderRadius: 4
                },
                {
                    label: 'Current Height (m)',
                    data: currentHeights,
                    backgroundColor: '#166534',
                    borderRadius: 4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                    labels: { boxWidth: 12 }
                },
                tooltip: {
                    callbacks: {
                        label: (ctx) => ` ${ctx.dataset.label}: ${ctx.raw} m`
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    title: { display: true, text: 'Height (meters)', font: { size: 11 } },
                    grid: { color: '#f1f5f9' }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

/**
 * 4. Location-wise Plantation Statistics (Horizontal Bar Chart)
 */
function renderLocationChart(locations) {
    const ctx = document.getElementById('locationPlantationChart');
    if (!ctx) return;

    const labels = (locations && locations.labels.length > 0) ? locations.labels : ['No Locations'];
    const values = (locations && locations.data.length > 0) ? locations.data : [0];

    new Chart(ctx, {
        type: 'bar',
        indexAxis: 'y',
        data: {
            labels: labels,
            datasets: [{
                label: 'Registered Trees',
                data: values,
                backgroundColor: '#059669',
                hoverBackgroundColor: '#047857',
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    ticks: { precision: 0 },
                    grid: { color: '#f1f5f9' }
                },
                y: {
                    grid: { display: false }
                }
            }
        }
    });
}
