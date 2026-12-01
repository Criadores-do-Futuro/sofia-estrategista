/** O modo do interruptor da Sofia neste computador (o mesmo `Modo` de hooks/interruptor.ts). */
export type ModoDoInterruptor = 'ligada' | 'so-quando-chamada' | 'desligada'

declare module 'claude-code' {
  interface PluginState {
    'sofia-painel': {
      /** Se a pessoa chamou a Sofia pelo nome nesta sessão, pelo id da sessão. */
      chamada: StateFamily<boolean>
      /** Se o mod ofereceu ligar ("Estou desligada aqui. Quer que eu ligue?") no último prompt, pela sessão. */
      ofereceuLigar: StateFamily<boolean>
      /** Se o último prompt da pessoa deixa o modelo trocar o modo pela skill, pela sessão. */
      podeTrocarModo: StateFamily<boolean>
      /** Se o mod pôs a linha do primeiro uso no último prompt (a resposta curta do modo vale no seguinte), pela sessão. */
      perguntouModo: StateFamily<boolean>
      /** Se a linha do primeiro uso já veio nesta sessão (sem chamar a Sofia, ela não volta), pela sessão. */
      avisouPrimeiroUso: StateFamily<boolean>
    }
  }
}
