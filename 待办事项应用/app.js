let todos = [
  { text: '买牛奶', done: false }
];

function renderTodos() {
  const list = document.getElementById('todoList');
  list.innerHTML = '';

  todos.forEach((todo, index) => {
    const li = document.createElement('li');
    li.className = 'todo-item';

    const span = document.createElement('span');
    span.textContent = todo.text;
    if (todo.done) {
      span.style.textDecoration = 'line-through';
      span.style.color = '#999';
    }

    const delBtn = document.createElement('button');
    delBtn.className = 'delete-btn';
    delBtn.textContent = '✕';
    delBtn.setAttribute('onclick', `removeTodo(${index})`);

    li.appendChild(span);
    li.appendChild(delBtn);
    list.appendChild(li);
  });

  updateStats();
}

function addTodo() {
  const input = document.getElementById('todoInput');
  const text = input.value.trim();

  if (!text) {
    alert('请输入待办内容！');
    return;
  }

  todos.push({ text: text, done: false });
  input.value = '';
  renderTodos();
}

function removeTodo(index) {
  todos.splice(index, 1);
  renderTodos();
}

function updateStats() {
  var total = document.getElementById('totalCount');
  var done = document.getElementById('doneCount');

  total.textContent = todos.length;
  done.textContent = todos.filter(function(t) { return t.done; }).length;
}

// 初始渲染
renderTodos();
