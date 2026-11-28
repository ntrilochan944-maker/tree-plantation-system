/**
 * Tree Plantation and Monitoring System
 * Core UI/UX Interactions, Modal Controllers & Form Validation
 */

document.addEventListener('DOMContentLoaded', () => {
    // -------------------------------------------------------------
    // 1. Mobile Sidebar Navigation Toggle
    // -------------------------------------------------------------
    const sidebar = document.getElementById('sidebar');
    const mobileToggle = document.getElementById('mobileToggle');
    const sidebarBackdrop = document.getElementById('sidebarBackdrop');

    if (mobileToggle && sidebar) {
        mobileToggle.addEventListener('click', () => {
            sidebar.classList.toggle('show');
            if (sidebarBackdrop) sidebarBackdrop.classList.toggle('show');
        });

        if (sidebarBackdrop) {
            sidebarBackdrop.addEventListener('click', () => {
                sidebar.classList.remove('show');
                sidebarBackdrop.classList.remove('show');
            });
        }
    }

    // -------------------------------------------------------------
    // 2. Alert / Flash Auto-dismiss & Close Buttons
    // -------------------------------------------------------------
    const alertCloses = document.querySelectorAll('.alert-close');
    alertCloses.forEach(btn => {
        btn.addEventListener('click', () => {
            const alert = btn.closest('.alert');
            if (alert) alert.remove();
        });
    });

    // -------------------------------------------------------------
    // 3. Generic Modal Helpers (supports native <dialog>)
    // -------------------------------------------------------------
    window.openModal = function (modalId) {
        const dialog = document.getElementById(modalId);
        if (dialog && typeof dialog.showModal === 'function') {
            dialog.showModal();
        } else if (dialog) {
            dialog.setAttribute('open', 'true');
        }
    };

    window.closeModal = function (modalId) {
        const dialog = document.getElementById(modalId);
        if (dialog && typeof dialog.close === 'function') {
            dialog.close();
        } else if (dialog) {
            dialog.removeAttribute('open');
        }
    };

    // Close modal on click on backdrop for native <dialog>
    document.querySelectorAll('dialog.custom-modal').forEach(dialog => {
        dialog.addEventListener('click', (event) => {
            const rect = dialog.getBoundingClientRect();
            const isInDialog = (
                rect.top <= event.clientY &&
                event.clientY <= rect.top + rect.height &&
                rect.left <= event.clientX &&
                event.clientX <= rect.left + rect.width
            );
            if (!isInDialog) {
                dialog.close();
            }
        });
    });

    // -------------------------------------------------------------
    // 4. View Tree Details Modal with AJAX
    // -------------------------------------------------------------
    window.viewTreeDetails = function (treeId) {
        const modal = document.getElementById('viewTreeModal');
        const content = document.getElementById('viewTreeContent');
        if (!modal || !content) return;

        content.innerHTML = `
            <div style="text-align: center; padding: 40px;">
                <i class="fa-solid fa-spinner fa-spin fa-2x" style="color: var(--primary);"></i>
                <p style="margin-top: 10px; color: var(--text-muted);">Loading tree record details...</p>
            </div>
        `;
        window.openModal('viewTreeModal');

        fetch(`/trees/view/${treeId}`)
            .then(res => res.json())
            .then(data => {
                if (!data.success) {
                    content.innerHTML = `<div class="alert alert-danger">${data.error || 'Unable to load details.'}</div>`;
                    return;
                }

                const t = data.tree;
                const statusBadgeClass = {
                    'Healthy': 'badge-healthy',
                    'Needs Attention': 'badge-attention',
                    'Critical': 'badge-critical',
                    'Dead': 'badge-dead'
                }[t.health_status] || 'badge-healthy';

                let monitoringRows = '';
                if (data.monitoring && data.monitoring.length > 0) {
                    data.monitoring.forEach(m => {
                        monitoringRows += `
                            <tr>
                                <td>${m.inspection_date}</td>
                                <td>${m.height} m</td>
                                <td><span class="badge ${statusBadgeClass}">${m.health_status}</span></td>
                                <td>${m.inspector_name}</td>
                                <td>${m.disease_damage_notes || 'None'}</td>
                            </tr>
                        `;
                    });
                } else {
                    monitoringRows = `<tr><td colspan="5" style="text-align:center; color: var(--text-muted);">No inspections logged yet.</td></tr>`;
                }

                let maintenanceRows = '';
                if (data.maintenance && data.maintenance.length > 0) {
                    data.maintenance.forEach(mt => {
                        const activities = [];
                        if (mt.watering) activities.push('Watering');
                        if (mt.fertilization) activities.push('Fertilization');
                        if (mt.pruning) activities.push('Pruning');
                        if (mt.disease_treatment) activities.push('Treatment');

                        maintenanceRows += `
                            <tr>
                                <td>${mt.maintenance_date}</td>
                                <td>${activities.join(', ') || 'General'}</td>
                                <td>${mt.performed_by}</td>
                                <td>${mt.notes || 'Routine check'}</td>
                            </tr>
                        `;
                    });
                } else {
                    maintenanceRows = `<tr><td colspan="4" style="text-align:center; color: var(--text-muted);">No maintenance logs found.</td></tr>`;
                }

                content.innerHTML = `
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 16px;">
                        <div>
                            <h3 style="font-size: 18px; color: var(--primary); font-weight: 700;">${t.name} (${t.tree_code})</h3>
                            <p style="font-size: 13px; color: var(--text-muted); font-style: italic;">${t.species}</p>
                        </div>
                        <span class="badge ${statusBadgeClass}" style="font-size: 12px; padding: 5px 12px;">${t.health_status}</span>
                    </div>

                    <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; background: #f8fafc; padding: 14px; border-radius: var(--radius-md); margin-bottom: 20px; border: 1px solid var(--border-color);">
                        <div><strong>Location:</strong> ${t.location_name || 'N/A'} (${t.location_city || ''})</div>
                        <div><strong>Plantation Date:</strong> ${t.plantation_date}</div>
                        <div><strong>Initial Height:</strong> ${t.initial_height} m</div>
                        <div><strong>Current Height:</strong> ${t.current_height} m</div>
                        <div><strong>Watering Frequency:</strong> ${t.watering_frequency}</div>
                        <div><strong>Coordinates:</strong> ${t.latitude || 0}, ${t.longitude || 0}</div>
                        <div style="grid-column: span 2;"><strong>Description:</strong> ${t.description || 'No additional notes.'}</div>
                    </div>

                    <h4 style="font-size: 14px; font-weight: 700; color: #334155; margin-bottom: 8px;">
                        <i class="fa-solid fa-clipboard-check" style="color: var(--primary);"></i> Monitoring History
                    </h4>
                    <div class="table-responsive" style="margin-bottom: 20px;">
                        <table class="data-table" style="font-size: 12px;">
                            <thead>
                                <tr>
                                    <th>Date</th>
                                    <th>Height</th>
                                    <th>Status</th>
                                    <th>Inspector</th>
                                    <th>Observations</th>
                                </tr>
                            </thead>
                            <tbody>${monitoringRows}</tbody>
                        </table>
                    </div>

                    <h4 style="font-size: 14px; font-weight: 700; color: #334155; margin-bottom: 8px;">
                        <i class="fa-solid fa-hand-holding-droplet" style="color: var(--secondary-dark);"></i> Maintenance History
                    </h4>
                    <div class="table-responsive">
                        <table class="data-table" style="font-size: 12px;">
                            <thead>
                                <tr>
                                    <th>Date</th>
                                    <th>Activities</th>
                                    <th>Performed By</th>
                                    <th>Notes</th>
                                </tr>
                            </thead>
                            <tbody>${maintenanceRows}</tbody>
                        </table>
                    </div>
                `;
            })
            .catch(err => {
                content.innerHTML = `<div class="alert alert-danger">Error fetching tree data: ${err.message}</div>`;
            });
    };

    // -------------------------------------------------------------
    // 5. Delete Confirmation Modal
    // -------------------------------------------------------------
    window.confirmDelete = function (formAction, itemName) {
        const modal = document.getElementById('deleteConfirmModal');
        const text = document.getElementById('deleteItemName');
        const form = document.getElementById('deleteForm');

        if (text) text.textContent = itemName || 'this item';
        if (form) form.action = formAction;

        window.openModal('deleteConfirmModal');
    };

    // -------------------------------------------------------------
    // 6. Generic Form Validation
    // -------------------------------------------------------------
    const forms = document.querySelectorAll('form[data-validate="true"]');
    forms.forEach(form => {
        form.addEventListener('submit', (e) => {
            const requiredFields = form.querySelectorAll('[required]');
            let valid = true;

            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    valid = false;
                    field.classList.add('is-invalid');
                } else {
                    field.classList.remove('is-invalid');
                }
            });

            if (!valid) {
                e.preventDefault();
                alert('Please fill out all mandatory fields highlighted in red.');
            }
        });
    });
});
