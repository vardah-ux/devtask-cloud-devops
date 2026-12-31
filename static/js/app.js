
"use strict";

let tasks = [];
let deleteTaskId = null;
let feedbackTimer = null;

const element = (id) => document.getElementById(id);

const taskModal = new bootstrap.Modal(
    element("taskModal")
);

const deleteModal = new bootstrap.Modal(
    element("deleteModal")
);


// ========================================
// API communication
// ========================================

async function apiRequest(url, options = {}) {

    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        }
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(
            data.error || `Request failed (${response.status})`
        );
    }

    return data;
}


// ========================================
// Feedback messages
// ========================================

function showFeedback(message, type = "success") {

    const feedback = element("feedback");

    clearTimeout(feedbackTimer);

    feedback.className = `alert alert-${type}`;
    feedback.textContent = message;

    feedbackTimer = setTimeout(() => {
        feedback.classList.add("d-none");
    }, 4500);
}


function showInlineError(id, message) {

    const error = element(id);

    error.textContent = message;
    error.classList.remove("d-none");
}


function clearInlineError(id) {

    const error = element(id);

    error.textContent = "";
    error.classList.add("d-none");
}


// ========================================
// Dashboard statistics
// ========================================

function renderStats(stats) {

    element("totalTasks").textContent = stats.total;

    element("pendingTasks").textContent = stats.pending;

    element("inProgressTasks").textContent =
        stats.in_progress;

    element("completedTasks").textContent =
        stats.completed;

    element("completionPercentage").textContent =
        `${stats.completion_percentage}%`;

    element("completionBar").style.width =
        `${stats.completion_percentage}%`;

    element("progressTrack").setAttribute(
        "aria-valuenow",
        stats.completion_percentage
    );

    element("progressDescription").textContent =
        `${stats.completed} of ${stats.total} tasks completed`;
}


// ========================================
// Load application data
// ========================================

async function refreshDashboard() {

    const [taskData, stats] = await Promise.all([
        apiRequest("/api/tasks"),
        apiRequest("/api/stats")
    ]);

    tasks = taskData;

    renderStats(stats);
    renderTasks();
}


// ========================================
// Search and filtering
// ========================================

function getFilteredTasks() {

    const search = element("searchInput")
        .value.trim().toLowerCase();

    const status = element("statusFilter").value;

    const priority = element("priorityFilter").value;

    return tasks.filter(task => {

        const matchesSearch =
            task.title.toLowerCase().includes(search) ||
            (task.description || "")
                .toLowerCase().includes(search);

        const matchesStatus =
            !status || task.status === status;

        const matchesPriority =
            !priority || task.priority === priority;

        return matchesSearch &&
               matchesStatus &&
               matchesPriority;
    });
}


// ========================================
// Helper functions
// ========================================

function createElement(tag, className, text) {

    const node = document.createElement(tag);

    if (className) {
        node.className = className;
    }

    if (text !== undefined) {
        node.textContent = text;
    }

    return node;
}


function formatDate(value) {

    if (!value) {
        return "No deadline";
    }

    const date = new Date(`${value}T00:00:00`);

    if (Number.isNaN(date.getTime())) {
        return value;
    }

    return date.toLocaleDateString("en-GB", {
        day: "numeric",
        month: "short",
        year: "numeric"
    });
}


function getStatusClass(status) {

    const classes = {
        "Pending": "pending",
        "In Progress": "progress",
        "Completed": "completed"
    };

    return classes[status] || "pending";
}


function createIconButton(icon, label, className, action) {

    const button = createElement(
        "button",
        `icon-button ${className || ""}`
    );

    button.type = "button";
    button.title = label;

    button.setAttribute("aria-label", label);

    const iconElement = createElement("i", `bi ${icon}`);

    iconElement.setAttribute("aria-hidden", "true");

    button.appendChild(iconElement);

    button.addEventListener("click", action);

    return button;
}


// ========================================
// Render task cards
// ========================================

function renderTasks() {

    const taskList = element("taskList");

    const filteredTasks = getFilteredTasks();

    taskList.replaceChildren();

    element("taskCount").textContent =
        `${filteredTasks.length} of ${tasks.length} tasks`;

    if (filteredTasks.length === 0) {

        const empty = createElement("div", "empty-state");

        const icon = createElement("i", "bi bi-inbox");

        const heading = createElement(
            "h3",
            "fs-5 mt-3",
            tasks.length === 0
                ? "No tasks yet"
                : "No matching tasks"
        );

        const message = createElement(
            "p",
            "small",
            tasks.length === 0
                ? "Create your first task to get started."
                : "Try changing your search or filters."
        );

        empty.append(icon, heading, message);

        taskList.appendChild(empty);

        return;
    }

    filteredTasks.forEach(task => {

        const statusClass = getStatusClass(task.status);

        const card = createElement("article", "task-card");

        const indicator = createElement(
            "span",
            `task-indicator indicator-${statusClass}`
        );

        indicator.setAttribute("aria-hidden", "true");

        const content = createElement("div", "task-content");

        const title = createElement(
            "h3",
            "task-title",
            task.title
        );

        const description = createElement(
            "p",
            "task-description",
            task.description || "No description"
        );

        const meta = createElement("div", "task-meta");

        const priority = createElement(
            "span",
            `task-badge priority-${task.priority.toLowerCase()}`,
            `${task.priority} Priority`
        );

        const status = createElement(
            "span",
            `task-badge status-${statusClass}`,
            task.status
        );

        const deadline = createElement(
            "span",
            "task-deadline",
            formatDate(task.deadline)
        );

        meta.append(priority, status, deadline);

        content.append(title, description, meta);

        const actions = createElement("div", "task-actions");

        const statusSelect = createElement(
            "select",
            "form-select status-select"
        );

        statusSelect.setAttribute(
            "aria-label",
            `Change status of ${task.title}`
        );

        ["Pending", "In Progress", "Completed"]
            .forEach(value => {

                const option = createElement(
                    "option",
                    "",
                    value
                );

                option.value = value;

                option.selected = task.status === value;

                statusSelect.appendChild(option);
            });

        statusSelect.addEventListener("change", () => {
            updateTaskStatus(
                task.id,
                statusSelect.value,
                statusSelect,
                task.status
            );
        });

        const editButton = createIconButton(
            "bi-pencil",
            `Edit ${task.title}`,
            "",
            () => openEditModal(task.id)
        );

        const deleteButton = createIconButton(
            "bi-trash",
            `Delete ${task.title}`,
            "delete-button",
            () => openDeleteModal(task)
        );

        actions.append(
            statusSelect,
            editButton,
            deleteButton
        );

        card.append(indicator, content, actions);

        taskList.appendChild(card);
    });
}


// ========================================
// Create task modal
// ========================================

function openCreateModal() {

    element("taskForm").reset();

    clearInlineError("formError");

    element("taskId").value = "";

    element("taskPriority").value = "Medium";

    element("taskStatus").value = "Pending";

    element("taskModalTitle").textContent =
        "Create New Task";

    element("saveTaskButton").textContent =
        "Create Task";

    taskModal.show();
}


// ========================================
// Edit task modal
// ========================================

async function openEditModal(id) {

    try {

        const task = await apiRequest(`/api/tasks/${id}`);

        clearInlineError("formError");

        element("taskId").value = task.id;

        element("taskTitle").value = task.title;

        element("taskDescription").value =
            task.description || "";

        element("taskPriority").value = task.priority;

        element("taskStatus").value = task.status;

        element("taskDeadline").value =
            task.deadline || "";

        element("taskModalTitle").textContent =
            "Edit Task";

        element("saveTaskButton").textContent =
            "Save Changes";

        taskModal.show();

    } catch (error) {

        showFeedback(error.message, "danger");
    }
}


// ========================================
// Save task — POST or PUT
// ========================================

async function saveTask(event) {

    event.preventDefault();

    clearInlineError("formError");

    const id = element("taskId").value;

    const data = {
        title: element("taskTitle").value.trim(),

        description:
            element("taskDescription").value.trim(),

        priority: element("taskPriority").value,

        status: element("taskStatus").value,

        deadline: element("taskDeadline").value || null
    };

    if (!data.title) {

        showInlineError(
            "formError",
            "Please enter a task title."
        );

        return;
    }

    const button = element("saveTaskButton");

    const originalText = button.textContent;

    button.disabled = true;
    button.textContent = "Saving...";

    try {

        await apiRequest(
            id ? `/api/tasks/${id}` : "/api/tasks",
            {
                method: id ? "PUT" : "POST",
                body: JSON.stringify(data)
            }
        );

    } catch (error) {

        showInlineError("formError", error.message);

        return;

    } finally {

        button.disabled = false;
        button.textContent = originalText;
    }

    taskModal.hide();

    try {

        await refreshDashboard();

        showFeedback(
            id
                ? "Task updated successfully."
                : "Task created successfully."
        );

    } catch (error) {

        showFeedback(
            "Task saved, but the dashboard could not refresh. Reload the page.",
            "warning"
        );
    }
}


// ========================================
// Update status — PATCH
// ========================================

async function updateTaskStatus(
    id,
    status,
    select,
    previousStatus
) {

    select.disabled = true;

    try {

        await apiRequest(
            `/api/tasks/${id}/status`,
            {
                method: "PATCH",
                body: JSON.stringify({ status })
            }
        );

    } catch (error) {

        select.value = previousStatus;

        showFeedback(error.message, "danger");

        return;

    } finally {

        select.disabled = false;
    }

    try {

        await refreshDashboard();

        showFeedback("Task status updated.");

    } catch (error) {

        showFeedback(
            "Status saved. Reload the page to refresh the dashboard.",
            "warning"
        );
    }
}


// ========================================
// Delete task modal
// ========================================

function openDeleteModal(task) {

    deleteTaskId = task.id;

    clearInlineError("deleteError");

    element("deleteTaskName").textContent = task.title;

    deleteModal.show();
}


// ========================================
// Delete task — DELETE
// ========================================

async function confirmDelete() {

    if (deleteTaskId === null) {
        return;
    }

    clearInlineError("deleteError");

    const button = element("confirmDeleteButton");

    button.disabled = true;
    button.textContent = "Deleting...";

    try {

        await apiRequest(
            `/api/tasks/${deleteTaskId}`,
            { method: "DELETE" }
        );

    } catch (error) {

        showInlineError("deleteError", error.message);

        return;

    } finally {

        button.disabled = false;
        button.textContent = "Delete Task";
    }

    deleteTaskId = null;

    deleteModal.hide();

    try {

        await refreshDashboard();

        showFeedback("Task deleted successfully.");

    } catch (error) {

        showFeedback(
            "Task deleted. Reload the page to refresh the dashboard.",
            "warning"
        );
    }
}


// ========================================
// Event listeners
// ========================================

element("newTaskButton").addEventListener(
    "click",
    openCreateModal
);

element("taskForm").addEventListener(
    "submit",
    saveTask
);

element("confirmDeleteButton").addEventListener(
    "click",
    confirmDelete
);

element("searchInput").addEventListener(
    "input",
    renderTasks
);

element("statusFilter").addEventListener(
    "change",
    renderTasks
);

element("priorityFilter").addEventListener(
    "change",
    renderTasks
);

element("taskModal").addEventListener(
    "shown.bs.modal",
    () => element("taskTitle").focus()
);


// ========================================
// Initialize application
// ========================================

refreshDashboard().catch(error => {

    showFeedback(
        `Unable to load DevTask: ${error.message}`,
        "danger"
    );

    element("taskList").textContent =
        "Unable to load tasks. Please reload the page.";
});
