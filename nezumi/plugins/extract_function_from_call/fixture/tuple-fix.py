def create_id_pid_tuple(id, pid):
    return (id, pid)


pairs = map(create_id_pid_tuple, ids, pids)
