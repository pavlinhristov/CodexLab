const tasksEl = document.querySelector('#tasks');
const message = document.querySelector('#message');
const form = document.querySelector('#task-form');
const search = document.querySelector('#search');
const priorityFilter = document.querySelector('#priority-filter');
const sort = document.querySelector('#sort');
const cancelEdit = document.querySelector('#cancel-edit');
const githubInput = document.createElement('input'); githubInput.type = 'url'; githubInput.name = 'github_url'; githubInput.placeholder = 'https://github.com/owner/repo/issues/123';
const githubLabel = document.createElement('label'); githubLabel.textContent = 'GITHUB ISSUE OR PR (OPTIONAL)'; githubLabel.htmlFor = 'github-url'; githubInput.id = 'github-url'; form.querySelector('.add-button').before(githubLabel, githubInput);
let status = '';
let editingId = null;
let requestNumber = 0;

document.querySelector('#today').textContent = new Intl.DateTimeFormat(undefined, { weekday: 'long', month: 'long', day: 'numeric' }).format(new Date());

async function request(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(typeof body.detail === 'string' ? body.detail : `Request failed (${response.status}).`);
  }
  return response.status === 204 ? null : response.json();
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
    button.setAttribute('aria-label', task.status === 'done' ? `Reopen ${task.title}` : `Complete ${task.title}`);
    button.textContent = task.status === 'done' ? '✓' : '';
    button.addEventListener('click', async () => {
      button.disabled = true;
      try { await request(`/tasks/${task.id}/${task.status === 'done' ? 'reopen' : 'complete'}`, { method: 'POST' }); await refresh(); }
      catch (error) { showError(error); button.disabled = false; }
    });
    const content = document.createElement('div'); content.className = 'task-content';
    const title = document.createElement('h3'); title.className = 'task-title'; title.textContent = task.title;
    const description = document.createElement('p'); description.className = 'task-description'; description.textContent = task.description;
    const meta = document.createElement('div'); meta.className = 'task-meta';
    const priority = document.createElement('span'); priority.className = `priority ${task.priority}`; priority.textContent = task.priority;
    const created = document.createElement('span'); created.textContent = `Added ${new Date(task.created_at).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })}`;
    meta.append(priority, created); content.append(title, description, meta);
    if (task.github_url) {
      const link = document.createElement('a'); link.href = task.github_url; link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = 'GitHub issue / PR'; meta.append(link);
      const check = document.createElement('button'); check.type = 'button'; check.textContent = 'Check status';
      check.addEventListener('click', async () => { check.disabled = true; try { const result = await request(`/tasks/${task.id}/github`); check.textContent = result.state; } catch (error) { showError(error); check.disabled = false; } }); meta.append(check);
    }
    const number = document.createElement('span'); number.className = 'task-number'; number.textContent = `#${String(task.id).padStart(2, '0')}`;
    const actions = document.createElement('div'); actions.className = 'task-actions';
    const edit = document.createElement('button'); edit.type = 'button'; edit.textContent = 'Edit'; edit.setAttribute('aria-label', `Edit ${task.title}`);
    edit.addEventListener('click', () => {
      editingId = task.id; form.elements.title.value = task.title; form.elements.description.value = task.description; form.elements.priority.value = task.priority; githubInput.value = task.github_url || '';
      document.querySelector('#form-heading').textContent = 'Edit task'; form.querySelector('button[type=submit]').textContent = 'Save changes'; cancelEdit.hidden = false; form.elements.title.focus();
    });
    const remove = document.createElement('button'); remove.type = 'button'; remove.textContent = 'Delete'; remove.setAttribute('aria-label', `Delete ${task.title}`);
    remove.addEventListener('click', async () => {
      if (!window.confirm(`Delete “${task.title}”? This cannot be undone.`)) return;
      remove.disabled = true;
      try { await request(`/tasks/${task.id}`, { method: 'DELETE' }); if (editingId === task.id) resetForm(); await refresh(); }
      catch (error) { showError(error); remove.disabled = false; }
    });
    actions.append(edit, remove); row.append(button, content, number, actions); tasksEl.append(row);
  }
}

function showError(error) { message.className = 'notice'; message.textContent = error.message || 'Something went wrong.'; }

async function refresh() {
  const current = ++requestNumber;
  const params = new URLSearchParams();
  if (status) params.set('status', status);
  if (search.value.trim()) params.set('q', search.value.trim());
  if (priorityFilter.value) params.set('priority', priorityFilter.value);
  if (sort.value) params.set('sort', sort.value);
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
priorityFilter.addEventListener('change', refresh);
sort.addEventListener('change', refresh);
function resetForm() {
  editingId = null; form.reset(); document.querySelector('#form-heading').textContent = 'Add a new task';
  form.querySelector('button[type=submit]').textContent = 'Add to my list'; cancelEdit.hidden = true;
}
cancelEdit.addEventListener('click', resetForm);
form.addEventListener('submit', async event => {
  event.preventDefault();
  const submit = form.querySelector('button[type=submit]'); submit.disabled = true;
  try {
    const isEditing = editingId !== null;
    await request(isEditing ? `/tasks/${editingId}` : '/tasks', { method: isEditing ? 'PUT' : 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title: form.elements.title.value, description: form.elements.description.value, priority: form.elements.priority.value, github_url: githubInput.value.trim() || null }) });
    resetForm(); status = ''; search.value = ''; priorityFilter.value = '';
    document.querySelectorAll('.tab').forEach(item => { const active = item.dataset.status === ''; item.classList.toggle('active', active); item.setAttribute('aria-pressed', String(active)); });
    await refresh();
  } catch (error) { showError(error); }
  finally { submit.disabled = false; }
});
refresh();
