PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

INSERT OR IGNORE INTO torneio (
    id_torneio, nome, modalidade, data_inicio, data_fim, status
) VALUES
    (1, 'Copa da Amizade', 'futebol', '2026-12-01', '2026-12-20', 'em_andamento'),
    (2, 'Desafio de Futsal', 'futsal', '2026-12-03', '2026-12-18', 'em_andamento');

INSERT OR IGNORE INTO equipe (id_equipe, nome) VALUES
    (1, 'Aurora FC'),
    (2, 'Estrela Azul'),
    (3, 'União Verde'),
    (4, 'Raio Branco');

INSERT OR IGNORE INTO torneio_equipe (id_torneio, id_equipe) VALUES
    (1, 1), (1, 2), (1, 3), (1, 4),
    (2, 1), (2, 2), (2, 3), (2, 4);

INSERT OR IGNORE INTO jogador (id_jogador, id_equipe, nome, numero_camisa) VALUES
    (1, 1, 'Davi Marques', 9),
    (2, 1, 'Khaylon Gabriel', 10),
    (3, 1, 'Mateus Delgado', 1),
    (4, 2, 'João Pedro', 7),
    (5, 2, 'Isac Guedes', 8),
    (6, 2, 'Caio Martins', 1),
    (7, 3, 'Ana Ribeiro', 11),
    (8, 3, 'Davi Rocha', 6),
    (9, 3, 'João Melo', 1),
    (10, 4, 'Sofia Barros', 10),
    (11, 4, 'Enzo Ferreira', 5),
    (12, 4, 'Gabriel Pinto', 1);

INSERT OR IGNORE INTO partida (
    id_partida, id_torneio, rodada, data_partida,
    id_equipe_mandante, id_equipe_visitante,
    gols_mandante, gols_visitante, status
) VALUES
    (1, 1, 1, '2026-12-08T09:00:00-03:00', 1, 2, 2, 1, 'finalizada'),
    (2, 1, 1, '2026-12-08T11:00:00-03:00', 3, 4, 1, 1, 'finalizada'),
    (3, 1, 2, '2026-12-10T09:00:00-03:00', 1, 3, 1, 2, 'finalizada'),
    (4, 1, 2, '2026-12-10T11:00:00-03:00', 2, 4, NULL, NULL, 'agendada'),
    (5, 2, 1, '2026-12-09T14:00:00-03:00', 1, 4, 2, 2, 'finalizada'),
    (6, 2, 1, '2026-12-09T16:00:00-03:00', 2, 3, NULL, NULL, 'agendada');

INSERT OR IGNORE INTO gol (id_gol, id_partida, id_jogador, minuto) VALUES
    (1, 1, 1, 12), (2, 1, 2, 38), (3, 1, 4, 55),
    (4, 2, 7, 20), (5, 2, 10, 61),
    (6, 3, 1, 14), (7, 3, 7, 49), (8, 3, 8, 72),
    (9, 5, 1, 8), (10, 5, 10, 22), (11, 5, 10, 33),
    (12, 5, 2, 39);

COMMIT;
