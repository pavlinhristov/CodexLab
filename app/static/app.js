const tasksEl = document.querySelector('#tasks');
const message = document.querySelector('#message');
const form = document.querySelector('#task-form');
const search = document.querySelector('#search');
let status = '';
let requestNumber = 0;

document.querySelector('#today').textContent = new Intl.DateTimeFormat(undefined, { weekday: 'long', month: 'long', day: 'numeric' }).format(new Date());

async function request(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(typeof body.detail === 'string' ? body.detail : `Request failed (${response.status}).`);
  }
  return response.json();
}

function render(tasks) {
  tasksEl.replaceChildren();
  document.querySelector('#visible-count').textContent = tasks.length;
  if (!tasks.length) {
    const empty = document.createElement('p');
    empty.className = 'empty';
    empty.textContent = 'Nothing here yet. Try another filter or add a task.';
    tasksEl.append(empty);
    return;
  }
  for (const task of tasks) {
    const row = document.createElement('article');
    row.className = `task${task.status === 'done' ? ' done' : ''}`;
    const button = document.createElement('button');
    button.className = `check${task.status === 'done' ? ' done' : ''}`;
    button.type = 'button';
    button.setAttribute('aria-label', task.status === 'done' ? `${task.title} is complete` : `Complete ${task.title}`);
    button.disabled = task.status === 'done';
    button.textContent = task.status === 'done' ? '✓' : '';
    button.addEventListener('click', async () => {
      button.disabled = true;
      try { await request(`/tasks/${task.id}/complete`, { method: 'POST' }); await refresh(); }
      catch (error) { showError(error); button.disabled = false; }
    });
    const content = document.createElement('div'); content.className = 'task-content';
    const title = document.createElement('h3'); title.className = 'task-title'; title.textContent = task.title;
    const description = document.createElement('p'); description.className = 'task-description'; description.textContent = task.description;
    const meta = document.createElement('div'); meta.className = 'task-meta';
    const priority = document.createElement('span'); priority.className = `priority ${task.priority}`; priority.textContent = task.priority;
    const created = document.createElement('span'); created.textContent = `Added ${new Date(task.created_at).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })}`;
    meta.append(priority, created); content.append(title, description, meta);
    const number = document.createElement('span'); number.className = 'task-number'; number.textContent = `#${String(task.id).padStart(2, '0')}`;
    row.append(button, content, number); tasksEl.append(row);
  }
}

function showError(error) { message.className = 'notice'; message.textContent = error.message || 'Something went wrong.'; }

async function refresh() {
  const current = ++requestNumber;
  const params = new URLSearchParams();
  if (status) params.set('status', status);
  if (search.value.trim()) params.set('q', search.value.trim());
  try {
    const [all, filtered] = await Promise.all([request('/tasks'), request(`/tasks${params.size ? `?${params}` : ''}`)]);
    if (current !== requestNumber) return;
    message.textContent = ''; message.className = '';
    document.querySelector('#count-all').textContent = all.length;
    document.querySelector('#count-open').textContent = all.filter(task => task.status === 'open').length;
    document.querySelector('#count-done').textContent = all.filter(task => task.status === 'done').length;
    render(filtered);
  } catch (error) { if (current === requestNumber) showError(error); }
}

document.querySelectorAll('.tab').forEach(tab => tab.addEventListener('click', () => {
  status = tab.dataset.status;
  document.querySelectorAll('.tab').forEach(item => { const active = item === tab; item.classList.toggle('active', active); item.setAttribute('aria-pressed', String(active)); });
  refresh();
}));
let timer;
search.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(refresh, 200); });
form.addEventListener('submit', async event => {
  event.preventDefault();
  const submit = form.querySelector('button[type=submit]'); submit.disabled = true;
  try {
    await request('/tasks', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: form.elements.title.value, description: form.elements.description.value, priority: form.elements.priority.value }) });
    form.reset(); status = ''; search.value = '';
    document.querySelectorAll('.tab').forEach(item => { const active = item.dataset.status === ''; item.classList.toggle('active', active); item.setAttribute('aria-pressed', String(active)); });
    await refresh();
  } catch (error) { showError(error); }
  finally { submit.disabled = false; }
});
refresh();
