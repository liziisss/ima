
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>TaskNote — Мои задачи</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f3f4f6;
    color: #333;
}

.container {
    max-width: 700px;
    margin: 40px auto;
    padding: 20px;
}

h1 {
    text-align: center;
    color: #333;
}

.subtitle {
    text-align: center;
    color: #777;
    margin-bottom: 30px;
}

.form {
    background: white;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 3px 10px #00000010;
}

input, select, textarea {
    width: 100%;
    padding: 12px;
    margin-bottom: 12px;
    border: 1px solid #ddd;
    border-radius: 7px;
    font-size: 15px;
}

textarea {
    resize: vertical;
    min-height: 70px;
}

button {
    border: none;
    padding: 12px 18px;
    border-radius: 7px;
    cursor: pointer;
    font-size: 14px;
}

.add-btn {
    width: 100%;
    background: #4f70d8;
    color: white;
}

.add-btn:hover {
    background: #3658bd;
}

.filters {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin: 25px 0;
}

.filters button {
    background: white;
    border: 1px solid #ddd;
}

.filters button:hover {
    background: #e5eaff;
}

.task {
    background: white;
    padding: 16px;
    margin-bottom: 12px;
    border-radius: 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    box-shadow: 0 2px 6px #00000008;
}

.task.done .task-title {
    text-decoration: line-through;
    color: #999;
}

.task-info {
    flex: 1;
    overflow-wrap: anywhere;
}

.task-title {
    font-weight: bold;
    margin-bottom: 7px;
}

.task-description {
    color: #777;
    font-size: 14px;
    margin-bottom: 7px;
}

.task-category {
    font-size: 12px;
    color: #4f70d8;
}

.task-date {
    font-size: 12px;
    color: #888;
    margin-top: 5px;
}

.delete-btn {
    background: #ffe5e5;
    color: #d33;
}

.complete-btn {
    background: #e4f6e9;
    color: #258344;
}

.empty {
    text-align: center;
    color: #999;
    margin-top: 30px;
}

@media (max-width: 500px) {
    .container {
        margin: 15px auto;
        padding: 12px;
    }
}
</style>
</head>

<body>

<div class="container">

    <h1>TaskNote</h1>
    <p class="subtitle">Твои задачи и заметки в одном месте</p>

    <div class="form">

        <input type="text" id="title"
        placeholder="Название задачи">

        <textarea id="description"
        placeholder="Описание или заметка..."></textarea>

        <select id="category">
            <option value="Учёба">Учёба</option>
            <option value="Работа">Работа</option>
            <option value="Личное">Личное</option>
        </select>

        <input type="date" id="date">

        <button class="add-btn" onclick="addTask()">
            + Добавить задачу
        </button>

    </div>

    <div class="filters">
        <button onclick="filterTasks('Все')">Все</button>
        <button onclick="filterTasks('Учёба')">Учёба</button>
        <button onclick="filterTasks('Работа')">Работа</button>
        <button onclick="filterTasks('Личное')">Личное</button>
    </div>

    <div id="taskList"></div>

</div>

<script>

let tasks = JSON.parse(localStorage.getItem("tasks")) || [];
let currentFilter = "Все";

function saveTasks() {
    localStorage.setItem("tasks", JSON.stringify(tasks));
}

function addTask() {

    const title = document.getElementById("title").value.trim();
    const description = document.getElementById("description").value.trim();
    const category = document.getElementById("category").value;
    const date = document.getElementById("date").value;

    if (title === "") {
        alert("Введите название задачи!");
        return;
    }

    const task = {
        id: Date.now(),
        title: title,
        description: description,
        category: category,
        date: date,
        done: false
    };

    tasks.push(task);

    saveTasks();
    renderTasks();

    document.getElementById("title").value = "";
    document.getElementById("description").value = "";
    document.getElementById("date").value = "";
}

function filterTasks(category) {
    currentFilter = category;
    renderTasks();
}

function completeTask(id) {
    tasks = tasks.map(task =>
        task.id === id
            ? {...task, done: !task.done}
            : task
    );

    saveTasks();
    renderTasks();
}

function deleteTask(id) {
    tasks = tasks.filter(task => task.id !== id);

    saveTasks();
    renderTasks();
}

function renderTasks() {

    const list = document.getElementById("taskList");
    list.innerHTML = "";

    const filteredTasks = currentFilter === "Все"
        ? tasks
        : tasks.filter(task => task.category === currentFilter);

    if (filteredTasks.length === 0) {
        list.innerHTML = '<p class="empty">Пока нет задач</p>';
        return;
    }

    filteredTasks.forEach(task => {

        const item = document.createElement("div");
        item.className = "task" + (task.done ? " done" : "");

        const info = document.createElement("div");
        info.className = "task-info";

        const title = document.createElement("div");
        title.className = "task-title";
        title.textContent = task.title;

        const description = document.createElement("div");
        description.className = "task-description";
        description.textContent = task.description;

        const category = document.createElement("div");
        category.className = "task-category";
        category.textContent = task.category;

        const date = document.createElement("div");
        date.className = "task-date";
        date.textContent = task.date
            ? "Срок: " + task.date
            : "";

        info.append(title, description, category, date);

        const complete = document.createElement("button");
        complete.className = "complete-btn";
        complete.textContent = task.done ? "↩" : "✓";
        complete.title = "Изменить статус";
        complete.onclick = () => completeTask(task.id);

        const remove = document.createElement("button");
        remove.className = "delete-btn";
        remove.textContent = "✕";
        remove.title = "Удалить задачу";
        remove.onclick = () => deleteTask(task.id);

        item.append(info, complete, remove);
        list.appendChild(item);
    });
}

renderTasks();

</script>

</body>
</html>
