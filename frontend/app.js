(() => {
  const DEFAULT_API = 'http://127.0.0.1:8000';
  const $ = (selector) => document.querySelector(selector);
  const state = { api: localStorage.getItem('campo-api') || DEFAULT_API, page: 'inicio', torneios: [], equipes: [], partidas: [], artilharia: [], dialogKind: '', busy: false };
  const pageInfo = {
    inicio: ['Visão geral', 'Acompanhe o que está acontecendo nos seus campeonatos.'],
    partidas: ['Partidas', 'Consulte a agenda e os resultados do torneio.'],
    equipes: ['Equipes', 'Gerencie as equipes que participam do campeonato.'],
    artilharia: ['Artilharia', 'Acompanhe os gols marcados por cada jogador.'],
  };
  const esc = (value = '') => String(value).replace(/[&<>"']/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]);
  const activeTournament = () => state.torneios.find((item) => String(item.id_torneio) === $('#tournamentSelect').value) || null;
  const tournamentId = () => $('#tournamentSelect').value;
  const initials = (name = '') => name.trim().split(/\s+/).slice(0, 2).map((word) => word[0] || '').join('').toUpperCase() || '??';
  const dateOnly = (value) => value ? new Date(`${value.slice(0, 10)}T12:00:00`).toLocaleDateString('pt-BR', { day: '2-digit', month: 'short' }).replace('.', '') : 'Data a definir';
  const dateTime = (value) => value ? new Date(value).toLocaleString('pt-BR', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }).replace('.', '') : 'Data a definir';
  const showToast = (message, error = false) => {
    const toast = $('#toast'); toast.textContent = message; toast.style.background = error ? '#8c3d32' : ''; toast.classList.add('show');
    clearTimeout(showToast.timer); showToast.timer = setTimeout(() => toast.classList.remove('show'), 3200);
  };
  const api = async (path, options = {}) => {
    const response = await fetch(`${state.api.replace(/\/$/, '')}${path}`, { ...options, headers: { ...(options.body ? { 'Content-Type': 'application/json' } : {}), ...options.headers } });
    if (response.status === 204) return null;
    const body = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(body?.error?.message || `A solicitação falhou (${response.status}).`);
    return body?.data;
  };
  const query = (values) => {
    const params = new URLSearchParams();
    Object.entries(values).forEach(([key, value]) => { if (value !== '' && value !== null && value !== undefined) params.set(key, value); });
    const result = params.toString(); return result ? `?${result}` : '';
  };
  const setApiStatus = (online, detail = '') => {
    $('#apiDot').classList.toggle('offline', !online);
    $('#apiStatus').textContent = online ? 'API conectada' : 'API indisponível';
    $('#apiAddress').textContent = detail || state.api.replace(/^https?:\/\//, '');
    $('#connectionBanner').classList.toggle('hidden', online);
    if (!online) $('#connectionMessage').textContent = `Não foi possível acessar ${state.api}. Confira se o backend está em execução e se o endereço da API está correto.`;
  };
  const withTournament = (data) => tournamentId() ? { ...data, id_torneio: Number(tournamentId()) } : data;

  function navigate(page) {
    state.page = page;
    document.querySelectorAll('.nav-link').forEach((el) => el.classList.toggle('active', el.dataset.page === page));
    document.querySelectorAll('.page-view').forEach((el) => el.classList.toggle('active', el.id === `view-${page}`));
    $('#breadcrumb').textContent = pageInfo[page][0]; $('#pageTitle').textContent = pageInfo[page][0]; $('#pageSubtitle').textContent = pageInfo[page][1];
    if (page === 'partidas') loadMatches();
    if (page === 'equipes') loadTeams();
    if (page === 'artilharia') loadScorers();
  }
  function updateTeamOptions() {
    const options = state.equipes.map((team) => `<option value="${team.id_equipe}">${esc(team.nome)}</option>`).join('');
    ['#filterTeam', '#scorerTeamFilter'].forEach((selector) => {
      const element = $(selector); const before = element.value; const first = selector === '#filterTeam' ? 'Todas as equipes' : 'Todas as equipes';
      element.innerHTML = `<option value="">${first}</option>${options}`;
      if (state.equipes.some((team) => String(team.id_equipe) === before)) element.value = before;
    });
  }
  function renderTeamStrip() {
    const list = state.equipes.slice(0, 5);
    $('#teamStrip').innerHTML = list.length
      ? list.map((team) => `
          <div class="team-chip">
            <span class="team-emblem">${esc(initials(team.nome))}</span>
            <span>
              <strong>${esc(team.nome)}</strong>
              <small>Equipe inscrita</small>
            </span>
          </div>
        `).join('')
      : '<div class="no-data">Nenhuma equipe inscrita neste torneio.</div>';
  }
  function renderTeamGrid() {
    $('#teamGrid').innerHTML = state.equipes.map((team) => {
      const players = state.players?.filter((player) => player.id_equipe === team.id_equipe).length || 0;
      return `
        <article class="team-card">
          <span class="team-emblem">${esc(initials(team.nome))}</span>
          <span class="team-card-meta">
            <strong>${esc(team.nome)}</strong>
            <small>${players} ${players === 1 ? 'jogador cadastrado' : 'jogadores cadastrados'}</small>
          </span>
          <button
            class="icon-button team-card-arrow"
            data-add-player="${team.id_equipe}"
            data-team-name="${esc(team.nome)}"
            title="Cadastrar jogador"
            aria-label="Cadastrar jogador em ${esc(team.nome)}"
          >＋</button>
        </article>
      `;
    }).join('');
    $('#teamsEmpty').classList.toggle('hidden', state.equipes.length > 0);
  }
  function renderMatchList(matches, target) {
    if (!matches.length) {
      target.innerHTML = '<div class="no-data">Nenhuma partida encontrada para este torneio.</div>';
      return;
    }
    target.innerHTML = matches.slice(0, 4).map((match) => {
      const done = match.status === 'finalizada';
      const score = done ? `${match.gols_mandante ?? 0} : ${match.gols_visitante ?? 0}` : 'vs';
      return `
        <div class="match-row">
          <span class="match-round">R${match.rodada}</span>
          <span class="match-team">
            ${esc(match.nome_equipe_mandante || `Equipe ${match.id_equipe_mandante}`)}
          </span>
          <span class="match-score ${done ? '' : 'pending'}">${score}</span>
          <span class="match-team away">
            ${esc(match.nome_equipe_visitante || `Equipe ${match.id_equipe_visitante}`)}
          </span>
          <span class="badge ${done ? 'done' : 'pending'}">
            ${done ? 'Finalizada' : 'Agendada'}
          </span>
        </div>
      `;
    }).join('');
  }
  function renderMatchTable(matches) {
    $('#matchResultCount').textContent = matches.length;
    $('#matchesTable').innerHTML = matches.map((match) => {
      const done = match.status === 'finalizada';
      return `
        <tr>
          <td>
            <span class="table-date">
              <strong>Rodada ${match.rodada}</strong>
              <small>${esc(dateTime(match.data_partida))}</small>
            </span>
          </td>
          <td class="team-name-cell">
            ${esc(match.nome_equipe_mandante || `Equipe ${match.id_equipe_mandante}`)}
          </td>
          <td>
            <span class="table-score ${done ? '' : 'muted'}">
              ${done ? `${match.gols_mandante ?? 0} – ${match.gols_visitante ?? 0}` : 'vs'}
            </span>
          </td>
          <td class="team-name-cell">
            ${esc(match.nome_equipe_visitante || `Equipe ${match.id_equipe_visitante}`)}
          </td>
          <td>
            <span class="status-pill ${done ? 'done' : 'pending'}">
              ${done ? 'Finalizada' : 'Agendada'}
            </span>
            ${!done ? ` <button class="text-button score-match" data-match="${match.id_partida}">Placar</button>` : ''}
            <button class="text-button goal-match" data-match="${match.id_partida}">＋ Gol</button>
          </td>
        </tr>
      `;
    }).join('');
    $('#matchesEmpty').classList.toggle('hidden', matches.length > 0);
  }
  function renderScorers(list) {
    const total = list.reduce((sum, item) => sum + (Number(item.total_gols) || 0), 0);
    $('#statGoals').textContent = total; $('#scorerCount').textContent = list.length;
    $('#topScorers').innerHTML = list.length
      ? list.slice(0, 4).map((item, index) => `
          <div class="scorer-row">
            <span class="rank-number">${String(index + 1).padStart(2, '0')}</span>
            <span class="scorer-meta">
              <strong>${esc(item.nome_jogador)}</strong>
              <small>${esc(item.nome_equipe)}</small>
            </span>
            <span class="goal-count">
              ${item.total_gols}<small> gol${item.total_gols === 1 ? '' : 's'}</small>
            </span>
          </div>
        `).join('')
      : '<div class="no-data">A artilharia aparecerá quando houver gols registrados.</div>';
    $('#scorersTable').innerHTML = list.map((item, index) => `
      <tr class="${index === 0 && item.total_gols > 0 ? 'goal-leader' : ''}">
        <td>${index === 0 && item.total_gols > 0 ? '<span class="goal-medal">1</span>' : String(index + 1).padStart(2, '0')}</td>
        <td class="team-name-cell">${esc(item.nome_jogador)}</td>
        <td>${esc(item.nome_equipe)}</td>
        <td class="align-right"><span class="goal-count">${item.total_gols}</span></td>
      </tr>
    `).join('');
    $('#scorersEmpty').classList.toggle('hidden', list.length > 0);
  }
  function renderDashboard() {
    const selectedId = tournamentId();
    $('#statTournaments').textContent = state.torneios.length;
    $('#statTeams').textContent = state.equipes.length;
    $('#statMatches').textContent = state.partidas.length;
    $('#statFinished').textContent = state.partidas.filter((match) => match.status === 'finalizada').length;
    $('#navMatchCount').textContent = state.partidas.length;
    $('#statTeams').closest('.stat-card').querySelector('.stat-foot').textContent = selectedId ? 'no torneio selecionado' : 'em todos os torneios';
    renderMatchList(state.partidas, $('#recentMatches')); renderTeamStrip(); renderScorers(state.artilharia);
  }
  async function loadTeams() {
    try {
      const id = tournamentId();
      state.equipes = await api(id ? `/api/torneios/${id}/equipes` : '/api/equipes') || [];
      state.players = (await api('/api/jogadores')) || [];
      if (id) state.players = state.players.filter((player) => state.equipes.some((team) => team.id_equipe === player.id_equipe));
      updateTeamOptions(); renderTeamGrid(); renderTeamStrip(); renderDashboard();
    } catch (error) { showToast(error.message, true); }
  }
  async function loadMatches() {
    const filters = withTournament({
      rodada: $('#filterRound').value,
      id_equipe: $('#filterTeam').value,
      data_inicio: $('#filterStart').value,
      data_fim: $('#filterEnd').value,
    });
    try {
      const id = filters.id_torneio;
      const data = id
        ? await api(`/api/relatorios/partidas${query(filters)}`)
        : await api(`/api/partidas${query({
            rodada: filters.rodada,
            id_equipe: filters.id_equipe,
            data_inicio: filters.data_inicio,
            data_fim: filters.data_fim,
          })}`);
      renderMatchTable(data || []);
    } catch (error) { renderMatchTable([]); showToast(error.message, true); }
  }
  async function loadScorers() {
    const id = tournamentId();
    if (!id) {
      renderScorers([]);
      $('#scorersEmpty').classList.remove('hidden');
      $('#scorersEmpty').querySelector('small').textContent = 'Selecione um torneio para consultar a artilharia.';
      return;
    }
    try {
      const list = await api(`/api/relatorios/artilharia${query({ id_torneio: id, id_equipe: $('#scorerTeamFilter').value })}`) || [];
      renderScorers(list);
    } catch (error) { showToast(error.message, true); }
  }
  async function refreshAll() {
    if (state.busy) return;
    state.busy = true;
    try {
      state.torneios = await api('/api/torneios') || [];
      const select = $('#tournamentSelect');
      const previous = select.value;
      select.innerHTML = `<option value="">Todos os torneios</option>${state.torneios.map((item) => `<option value="${item.id_torneio}">${esc(item.nome)}</option>`).join('')}`;
      if (state.torneios.some((item) => String(item.id_torneio) === previous)) select.value = previous;
      const id = tournamentId();
      const teamPath = id ? `/api/torneios/${id}/equipes` : '/api/equipes';
      const [equipes, partidas, artilharia, jogadores] = await Promise.all([
        api(teamPath),
        id ? api(`/api/relatorios/partidas${query({ id_torneio: id })}`) : api('/api/partidas'),
        id ? api(`/api/relatorios/artilharia${query({ id_torneio: id })}`) : Promise.resolve([]),
        api('/api/jogadores'),
      ]);
      state.equipes = equipes || [];
      state.partidas = partidas || [];
      state.artilharia = artilharia || [];
      state.players = jogadores || [];
      if (id) state.players = state.players.filter((player) => state.equipes.some((team) => team.id_equipe === player.id_equipe));
      updateTeamOptions(); renderDashboard();
      setApiStatus(true);
      if (state.page === 'partidas') await loadMatches();
      if (state.page === 'equipes') await loadTeams();
      if (state.page === 'artilharia') await loadScorers();
    } catch (error) { setApiStatus(false); }
    finally { state.busy = false; }
  }

  const field = (label, name, type = 'text', options = {}) => {
    const required = options.required === false ? '' : 'required';
    const min = options.min !== undefined ? `min="${options.min}"` : '';
    const max = options.max !== undefined ? `max="${options.max}"` : '';
    const step = type === 'number' ? 'step="1"' : '';
    const nullable = options.nullable ? 'data-nullable="true"' : '';
    let input;
    if (options.choices) {
      input = `
        <select name="${name}" ${required} ${nullable}>
          <option value="">Selecione</option>
          ${options.choices.map(([value, text]) => `<option value="${esc(value)}">${esc(text)}</option>`).join('')}
        </select>
      `;
    } else {
      input = `
        <input
          name="${name}"
          type="${type}"
          ${required}
          ${min}
          ${max}
          ${step}
          ${nullable}
          ${options.maxLength ? `maxlength="${options.maxLength}"` : ''}
          ${options.placeholder ? `placeholder="${esc(options.placeholder)}"` : ''}
        />
      `;
    }
    return `<label>${label}${input}</label>`;
  };
  function openDialog(kind, extras = {}) {
    state.dialogKind = kind; const fields = $('#formFields'); const dialog = $('#formDialog'); let title = '';
    const teamOptions = state.equipes.map((team) => [team.id_equipe, team.nome]);
    const matchOptions = state.partidas.map((match) => [match.id_partida, `R${match.rodada} · ${match.nome_equipe_mandante} x ${match.nome_equipe_visitante}`]);
    const playerOptions = (state.players || []).map((player) => [
      player.id_jogador,
      `${player.nome} · ${state.equipes.find((team) => team.id_equipe === player.id_equipe)?.nome || 'Equipe'}`,
    ]);
    const formFields = (...items) => items.join('');
    const definitions = {
      tournament: [
        'Novo torneio',
        formFields(
          field('Nome do torneio', 'nome', 'text', { maxLength: 100 }),
          field('Modalidade', 'modalidade', 'select', {
            choices: [['futebol', 'Futebol'], ['futsal', 'Futsal']],
          }),
          field('Data de início', 'data_inicio', 'date', { required: false, nullable: true }),
          field('Data de fim', 'data_fim', 'date', { required: false, nullable: true }),
          field('Status', 'status', 'select', {
            required: false,
            choices: [
              ['planejado', 'Planejado'],
              ['em_andamento', 'Em andamento'],
              ['finalizado', 'Finalizado'],
            ],
          }),
        ),
      ],
      team: [
        'Cadastrar equipe',
        formFields(field('Nome da equipe', 'nome', 'text', { maxLength: 100 })),
      ],
      player: [
        `Novo jogador · ${esc(extras.teamName || '')}`,
        formFields(
          field('Equipe', 'id_equipe', 'select', { choices: state.equipes.map((team) => [team.id_equipe, team.nome]) }),
          field('Nome do jogador', 'nome', 'text', { maxLength: 100 }),
          field('Número da camisa', 'numero_camisa', 'number', {
            required: false,
            min: 1,
            max: 99,
            nullable: true,
          }),
        ),
      ],
      match: [
        'Agendar partida',
        formFields(
          field('Torneio', 'id_torneio', 'select', {
            choices: state.torneios.map((item) => [item.id_torneio, item.nome]),
          }),
          field('Rodada', 'rodada', 'number', { min: 1 }),
          field('Data e hora', 'data_partida', 'datetime-local', { required: false, nullable: true }),
          field('Equipe mandante', 'id_equipe_mandante', 'select', { choices: teamOptions }),
          field('Equipe visitante', 'id_equipe_visitante', 'select', { choices: teamOptions }),
        ),
      ],
      score: [
        'Registrar resultado',
        formFields(
          field('Partida', 'id_partida', 'select', {
            choices: matchOptions.filter((match) =>
              state.partidas.some((partida) =>
                String(partida.id_partida) === String(match[0]) && partida.status !== 'finalizada',
              ),
            ),
          }),
          field('Gols do mandante', 'gols_mandante', 'number', { min: 0 }),
          field('Gols do visitante', 'gols_visitante', 'number', { min: 0 }),
        ),
      ],
      goal: [
        'Registrar gol',
        formFields(
          field('Partida', 'id_partida', 'select', { choices: matchOptions }),
          field('Jogador', 'id_jogador', 'select', { choices: playerOptions }),
          field('Minuto', 'minuto', 'number', { required: false, min: 0, nullable: true }),
        ),
      ],
    };
    [title, fields.innerHTML] = definitions[kind];
    $('#dialogTitle').textContent = title;
    if (kind === 'player') fields.querySelector('[name="id_equipe"]').value = extras.teamId || '';
    if (kind === 'match' && tournamentId()) fields.querySelector('[name="id_torneio"]').value = tournamentId();
    if (kind === 'match') {
      const home = fields.querySelector('[name="id_equipe_mandante"]');
      const away = fields.querySelector('[name="id_equipe_visitante"]');
      home.addEventListener('change', () => {
        [...away.options].forEach((option) => {
          option.disabled = option.value && option.value === home.value;
        });
      });
    }
    if (kind === 'score' && extras.matchId) fields.querySelector('[name="id_partida"]').value = extras.matchId;
    if (kind === 'goal' && extras.matchId) fields.querySelector('[name="id_partida"]').value = extras.matchId;
    dialog.showModal();
  }
  async function submitDialog(event) {
    event.preventDefault(); const form = event.currentTarget; const kind = state.dialogKind; const values = Object.fromEntries(new FormData(form).entries());
    const nullable = (name) => {
      const input = form.elements.namedItem(name);
      if (input?.dataset.nullable === 'true' && values[name] === '') return null;
      return values[name];
    };
    const numeric = (...names) => {
      names.forEach((name) => {
        if (values[name] !== undefined && values[name] !== '') values[name] = Number(values[name]);
      });
    };
    try {
      if (kind === 'tournament') {
        ['data_inicio', 'data_fim'].forEach((name) => { values[name] = nullable(name); });
        if (!values.status) values.status = 'planejado';
        await api('/api/torneios', { method: 'POST', body: JSON.stringify(values) });
      }
      if (kind === 'team') {
        const team = await api('/api/equipes', { method: 'POST', body: JSON.stringify(values) });
        if (tournamentId()) await api(`/api/torneios/${tournamentId()}/equipes`, { method: 'POST', body: JSON.stringify({ id_equipe: team.id_equipe }) });
      }
      if (kind === 'player') {
        numeric('id_equipe', 'numero_camisa');
        values.numero_camisa = nullable('numero_camisa');
        await api('/api/jogadores', { method: 'POST', body: JSON.stringify(values) });
      }
      if (kind === 'match') {
        numeric('id_torneio', 'rodada', 'id_equipe_mandante', 'id_equipe_visitante');
        const data = nullable('data_partida');
        values.data_partida = data ? new Date(data).toISOString() : null;
        await api('/api/partidas', { method: 'POST', body: JSON.stringify(values) });
      }
      if (kind === 'score') {
        numeric('gols_mandante', 'gols_visitante');
        await api(`/api/partidas/${values.id_partida}/resultado`, {
          method: 'PATCH',
          body: JSON.stringify({
            gols_mandante: values.gols_mandante,
            gols_visitante: values.gols_visitante,
          }),
        });
      }
      if (kind === 'goal') {
        numeric('id_partida', 'id_jogador', 'minuto');
        values.minuto = nullable('minuto');
        await api('/api/gols', { method: 'POST', body: JSON.stringify(values) });
      }
      $('#formDialog').close(); showToast(kind === 'score' ? 'Resultado atualizado.' : kind === 'goal' ? 'Gol registrado.' : 'Cadastro salvo.');
      if (kind === 'tournament') {
        await refreshAll();
        const latest = state.torneios.at(-1);
        if (latest) $('#tournamentSelect').value = latest.id_torneio;
      }
      await refreshAll();
    } catch (error) {
      const old = form.querySelector('.dialog-error');
      if (old) old.remove();
      const notice = document.createElement('p');
      notice.className = 'dialog-error';
      notice.textContent = error.message;
      form.querySelector('.dialog-fields').prepend(notice);
    }
  }

  document.querySelectorAll('[data-page]').forEach((el) => el.addEventListener('click', () => navigate(el.dataset.page)));
  document.querySelectorAll('[data-go]').forEach((el) => el.addEventListener('click', () => navigate(el.dataset.go)));
  $('#todayLabel').textContent = new Intl.DateTimeFormat('pt-BR', {
    weekday: 'short',
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  }).format(new Date()).replace('.', '');
  $('#retryConnection').addEventListener('click', refreshAll);
  $('#tournamentSelect').addEventListener('change', refreshAll);
  $('#applyMatchFilters').addEventListener('click', loadMatches);
  $('#clearMatchFilters').addEventListener('click', () => {
    ['#filterRound', '#filterTeam', '#filterStart', '#filterEnd'].forEach((selector) => {
      $(selector).value = '';
    });
    loadMatches();
  });
  $('#scorerTeamFilter').addEventListener('change', loadScorers);
  $('#quickCreate').addEventListener('click', () => openDialog('tournament'));
  $('#addTeam').addEventListener('click', () => openDialog('team'));
  $('#addMatch').addEventListener('click', () => openDialog('match'));
  document.addEventListener('click', (event) => {
    const addPlayer = event.target.closest('[data-add-player]');
    if (addPlayer) {
      openDialog('player', {
        teamId: addPlayer.dataset.addPlayer,
        teamName: addPlayer.dataset.teamName,
      });
    }
    const score = event.target.closest('.score-match');
    if (score) openDialog('score', { matchId: score.dataset.match });
    const goal = event.target.closest('.goal-match');
    if (goal) openDialog('goal', { matchId: goal.dataset.match });
  });
  document.querySelectorAll('.close-dialog').forEach((button) => button.addEventListener('click', () => $('#formDialog').close()));
  $('#entityForm').addEventListener('submit', submitDialog);
  $('#apiSettings').addEventListener('click', () => {
    const address = window.prompt('Endereço base da API', state.api);
    if (address?.trim()) {
      state.api = address.trim().replace(/\/$/, '');
      localStorage.setItem('campo-api', state.api);
      refreshAll();
    }
  });
  refreshAll();
})();
