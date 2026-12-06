-- Modelo mínimo do sistema de torneios de futebol/futsal.
-- Pode ser executado mais de uma vez sem apagar os dados existentes.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS torneio (
    id_torneio INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL CHECK (length(trim(nome)) BETWEEN 1 AND 100),
    modalidade TEXT NOT NULL CHECK (modalidade IN ('futebol', 'futsal')),
    data_inicio TEXT,
    data_fim TEXT,
    status TEXT NOT NULL DEFAULT 'planejado'
        CHECK (status IN ('planejado', 'em_andamento', 'finalizado')),
    CHECK (data_inicio IS NULL OR date(data_inicio) IS NOT NULL),
    CHECK (data_fim IS NULL OR date(data_fim) IS NOT NULL),
    CHECK (data_inicio IS NULL OR data_fim IS NULL OR data_fim >= data_inicio)
);

CREATE TABLE IF NOT EXISTS equipe (
    id_equipe INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL CHECK (length(trim(nome)) BETWEEN 1 AND 100)
);

-- Uma equipe pode disputar vários torneios e um torneio pode ter várias equipes.
CREATE TABLE IF NOT EXISTS torneio_equipe (
    id_torneio INTEGER NOT NULL,
    id_equipe INTEGER NOT NULL,
    PRIMARY KEY (id_torneio, id_equipe),
    FOREIGN KEY (id_torneio) REFERENCES torneio(id_torneio) ON DELETE CASCADE,
    FOREIGN KEY (id_equipe) REFERENCES equipe(id_equipe) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS jogador (
    id_jogador INTEGER PRIMARY KEY AUTOINCREMENT,
    id_equipe INTEGER NOT NULL,
    nome TEXT NOT NULL CHECK (length(trim(nome)) BETWEEN 1 AND 100),
    numero_camisa INTEGER CHECK (numero_camisa IS NULL OR numero_camisa BETWEEN 1 AND 99),
    FOREIGN KEY (id_equipe) REFERENCES equipe(id_equipe) ON DELETE CASCADE,
    UNIQUE (id_equipe, numero_camisa)
);

CREATE TABLE IF NOT EXISTS partida (
    id_partida INTEGER PRIMARY KEY AUTOINCREMENT,
    id_torneio INTEGER NOT NULL,
    rodada INTEGER NOT NULL CHECK (rodada >= 1),
    data_partida TEXT,
    id_equipe_mandante INTEGER NOT NULL,
    id_equipe_visitante INTEGER NOT NULL,
    gols_mandante INTEGER CHECK (gols_mandante IS NULL OR gols_mandante >= 0),
    gols_visitante INTEGER CHECK (gols_visitante IS NULL OR gols_visitante >= 0),
    status TEXT NOT NULL DEFAULT 'agendada' CHECK (status IN ('agendada', 'finalizada')),
    CHECK (id_equipe_mandante <> id_equipe_visitante),
    CHECK (
        (status = 'agendada' AND gols_mandante IS NULL AND gols_visitante IS NULL)
        OR
        (status = 'finalizada' AND gols_mandante IS NOT NULL AND gols_visitante IS NOT NULL)
    ),
    FOREIGN KEY (id_torneio, id_equipe_mandante)
        REFERENCES torneio_equipe(id_torneio, id_equipe) ON DELETE CASCADE,
    FOREIGN KEY (id_torneio, id_equipe_visitante)
        REFERENCES torneio_equipe(id_torneio, id_equipe) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS gol (
    id_gol INTEGER PRIMARY KEY AUTOINCREMENT,
    id_partida INTEGER NOT NULL,
    id_jogador INTEGER NOT NULL,
    minuto INTEGER CHECK (minuto IS NULL OR minuto >= 0),
    FOREIGN KEY (id_partida) REFERENCES partida(id_partida) ON DELETE CASCADE,
    FOREIGN KEY (id_jogador) REFERENCES jogador(id_jogador) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_jogador_equipe ON jogador(id_equipe);
CREATE INDEX IF NOT EXISTS idx_partida_torneio_rodada ON partida(id_torneio, rodada);
CREATE INDEX IF NOT EXISTS idx_partida_data ON partida(data_partida);
CREATE INDEX IF NOT EXISTS idx_gol_partida ON gol(id_partida);
CREATE INDEX IF NOT EXISTS idx_gol_jogador ON gol(id_jogador);

-- Impede registrar gol de jogador que não pertence a uma das equipes da partida.
CREATE TRIGGER IF NOT EXISTS validar_equipe_do_autor_do_gol
BEFORE INSERT ON gol
FOR EACH ROW
WHEN NOT EXISTS (
    SELECT 1
    FROM partida AS p
    JOIN jogador AS j ON j.id_jogador = NEW.id_jogador
    WHERE p.id_partida = NEW.id_partida
      AND j.id_equipe IN (p.id_equipe_mandante, p.id_equipe_visitante)
)
BEGIN
    SELECT RAISE(ABORT, 'O jogador precisa pertencer a uma das equipes da partida.');
END;

CREATE TRIGGER IF NOT EXISTS validar_equipe_do_autor_do_gol_ao_atualizar
BEFORE UPDATE OF id_partida, id_jogador ON gol
FOR EACH ROW
WHEN NOT EXISTS (
    SELECT 1
    FROM partida AS p
    JOIN jogador AS j ON j.id_jogador = NEW.id_jogador
    WHERE p.id_partida = NEW.id_partida
      AND j.id_equipe IN (p.id_equipe_mandante, p.id_equipe_visitante)
)
BEGIN
    SELECT RAISE(ABORT, 'O jogador precisa pertencer a uma das equipes da partida.');
END;
