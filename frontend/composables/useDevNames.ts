/** Lazy developer names by id (matches and pilots only carry developerId). */
export function useDevNames() {
  const dev = useDeveloperStore()
  const pending = new Set<string>()

  function load(ids: string[]) {
    for (const id of ids) {
      if (!id || dev.profiles[id] || pending.has(id)) continue
      pending.add(id)
      dev
        .profile(id)
        .catch(() => undefined)
        .finally(() => pending.delete(id))
    }
  }

  function name(id: string) {
    return dev.profiles[id]?.name || 'Разработчик'
  }

  return { load, name, profile: (id: string) => dev.profiles[id] }
}
