package br.bakai.app

import android.app.Activity
import android.app.AlertDialog
import android.content.Context
import android.graphics.Color
import android.graphics.Typeface
import android.os.Bundle
import android.text.Editable
import android.text.InputType
import android.text.TextWatcher
import android.util.Base64
import android.view.Gravity
import android.widget.Button
import android.widget.EditText
import android.widget.HorizontalScrollView
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import java.security.SecureRandom
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.UUID
import kotlin.concurrent.thread

/**
 * BAKAI v0.1.0 — app unico do ecossistema, distribuido via Obtainium.
 *
 * Salas (sub-apps): Control (funcional, MiniPC via Tailscale),
 * Idea Hub (funcional, local-first: ideias e projetos guardados
 * no proprio celular, sem nuvem e sem custo), Aster Memory,
 * MCP Studio e Backup (telas honestas de "em construcao").
 *
 * Seguranca: PIN local (hash SHA-256 com sal, nunca o PIN puro),
 * acesso ao MiniPC somente pela rede privada Tailscale.
 * Nenhum segredo neste codigo.
 */
class MainActivity : Activity() {

    private val prefs by lazy { getSharedPreferences("bakai", Context.MODE_PRIVATE) }
    private lateinit var content: LinearLayout
    private var unlocked = false

    // Estado da busca/filtro do Idea Hub (mantido ao voltar da edicao).
    private var ideaSearchQuery = ""
    private var ideaStatusFilter = "Todas"

    companion object {
        val BG = Color.parseColor("#05070F")
        val CARD = Color.parseColor("#0E1526")
        val CYAN = Color.parseColor("#22D3EE")
        val AMBER = Color.parseColor("#F5B544")
        val RED = Color.parseColor("#F87171")
        val TEXT = Color.parseColor("#E8EEF7")
        val MUTED = Color.parseColor("#93A4BC")
        const val DEFAULT_SERVER = "http://100.114.143.97:8787"

        // Idea Hub: opcoes fixas e simples, sem depender de servidor.
        val IDEA_TYPES = listOf("Ideia", "Projeto")
        val IDEA_STATUSES = listOf("Nova", "Em andamento", "Pausada", "Concluída")
        const val IDEA_PREFS_KEY = "idea_hub_items"
    }

    /** Uma ideia ou projeto do Idea Hub, guardado no proprio celular. */
    private data class IdeaItem(
        val id: String,
        val title: String,
        val description: String,
        val type: String,
        val status: String,
        val createdAt: Long,
        val updatedAt: Long
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        showPinGate()
    }

    // ---------- utilidades de UI ----------

    private fun dp(v: Int): Int = (v * resources.displayMetrics.density).toInt()

    private fun text(s: String, size: Float = 16f, color: Int = TEXT, bold: Boolean = false): TextView =
        TextView(this).apply {
            text = s
            textSize = size
            setTextColor(color)
            if (bold) setTypeface(typeface, Typeface.BOLD)
            setPadding(0, dp(4), 0, dp(4))
        }

    private fun card(): LinearLayout = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL
        setBackgroundColor(CARD)
        setPadding(dp(16), dp(14), dp(16), dp(14))
        layoutParams = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { bottomMargin = dp(12) }
    }

    private fun button(label: String, onClick: () -> Unit): Button = Button(this).apply {
        text = label
        setTextColor(BG)
        setBackgroundColor(CYAN)
        setOnClickListener { onClick() }
        layoutParams = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { topMargin = dp(8) }
    }

    /** Botao discreto (fundo do cartao, texto claro) para acoes secundarias. */
    private fun secondaryButton(label: String, onClick: () -> Unit): Button = Button(this).apply {
        text = label
        setTextColor(TEXT)
        setBackgroundColor(BG)
        setOnClickListener { onClick() }
        layoutParams = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT,
            LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { topMargin = dp(8) }
    }

    /** Campo de texto no tema do app. */
    private fun inputField(hintText: String, initial: String = "", multiline: Boolean = false): EditText =
        EditText(this).apply {
            hint = hintText
            setText(initial)
            setTextColor(TEXT)
            setHintTextColor(MUTED)
            textSize = 15f
            if (multiline) {
                inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE
                minLines = 3
                gravity = Gravity.TOP or Gravity.START
            } else {
                inputType = InputType.TYPE_CLASS_TEXT
            }
        }

    /**
     * Fileira de opcoes que se excluem (ex.: tipo ou status).
     * A opcao escolhida fica ciano; tocar em outra troca na hora,
     * sem apagar o que ja foi digitado na tela.
     */
    private fun choiceRow(
        options: List<String>,
        selected: () -> String,
        onSelect: (String) -> Unit
    ): LinearLayout {
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(4) }
        }
        val buttons = mutableListOf<Button>()
        fun refresh() {
            for ((i, b) in buttons.withIndex()) {
                val isSelected = options[i] == selected()
                b.setBackgroundColor(if (isSelected) CYAN else BG)
                b.setTextColor(if (isSelected) BG else TEXT)
            }
        }
        for (option in options) {
            val b = Button(this).apply {
                text = option
                textSize = 13f
                layoutParams = LinearLayout.LayoutParams(
                    0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f
                ).apply { marginEnd = dp(6) }
                setOnClickListener {
                    onSelect(option)
                    refresh()
                }
            }
            buttons.add(b)
            row.addView(b)
        }
        refresh()
        return row
    }

    private fun mascot(heightDp: Int = 260): ImageView = ImageView(this).apply {
        setImageResource(R.drawable.asteroid)
        adjustViewBounds = true
        scaleType = ImageView.ScaleType.CENTER_CROP
        layoutParams = LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, dp(heightDp)
        ).apply { bottomMargin = dp(12) }
    }

    // ---------- PIN local ----------

    private fun hashPin(pin: String, salt: ByteArray): String {
        val md = MessageDigest.getInstance("SHA-256")
        md.update(salt)
        return Base64.encodeToString(md.digest(pin.toByteArray(Charsets.UTF_8)), Base64.NO_WRAP)
    }

    private fun showPinGate() {
        val hasPin = prefs.contains("pin_hash")
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(BG)
            setPadding(dp(24), dp(32), dp(24), dp(24))
            gravity = Gravity.CENTER_HORIZONTAL
        }
        root.addView(ImageView(this).apply {
            setImageResource(R.drawable.ic_launcher)
            layoutParams = LinearLayout.LayoutParams(dp(110), dp(110))
        })
        root.addView(text("BAKAI", 34f, TEXT, bold = true).apply { gravity = Gravity.CENTER })
        root.addView(
            text(
                if (hasPin) "Digite seu PIN para entrar" else "Crie um PIN de 4 a 8 digitos para proteger o app",
                15f, MUTED
            ).apply { gravity = Gravity.CENTER }
        )
        val input = EditText(this).apply {
            hint = "PIN"
            inputType = InputType.TYPE_CLASS_NUMBER or InputType.TYPE_NUMBER_VARIATION_PASSWORD
            setTextColor(TEXT)
            setHintTextColor(MUTED)
            gravity = Gravity.CENTER
            textSize = 22f
        }
        root.addView(input)
        root.addView(button(if (hasPin) "Entrar" else "Criar PIN e entrar") {
            val pin = input.text.toString().trim()
            if (pin.length !in 4..8) {
                toast("O PIN precisa ter de 4 a 8 digitos.")
                return@button
            }
            if (!hasPin) {
                val salt = ByteArray(16).also { SecureRandom().nextBytes(it) }
                prefs.edit()
                    .putString("pin_salt", Base64.encodeToString(salt, Base64.NO_WRAP))
                    .putString("pin_hash", hashPin(pin, salt))
                    .apply()
                unlocked = true
                showHome()
            } else {
                val salt = Base64.decode(prefs.getString("pin_salt", ""), Base64.NO_WRAP)
                if (hashPin(pin, salt) == prefs.getString("pin_hash", "")) {
                    unlocked = true
                    showHome()
                } else {
                    toast("PIN incorreto.")
                    input.text.clear()
                }
            }
        })
        root.addView(
            text("Acesso ao MiniPC somente pela rede privada Tailscale.", 13f, MUTED)
                .apply { gravity = Gravity.CENTER }
        )
        setContentView(ScrollView(this).apply { setBackgroundColor(BG); addView(root) })
    }

    private fun toast(s: String) = Toast.makeText(this, s, Toast.LENGTH_LONG).show()

    // ---------- estrutura principal ----------

    private fun showHome() {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(BG)
        }
        val header = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(16), dp(12), dp(16), dp(8))
        }
        header.addView(ImageView(this).apply {
            setImageResource(R.drawable.ic_launcher)
            layoutParams = LinearLayout.LayoutParams(dp(44), dp(44))
        })
        header.addView(text("  BAKAI", 24f, TEXT, bold = true))
        header.addView(text("   v0.1.0", 13f, MUTED))
        root.addView(header)

        content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(16), dp(8), dp(16), dp(16))
        }
        root.addView(ScrollView(this).apply {
            layoutParams = LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f
            )
            addView(content)
        })

        val nav = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            setBackgroundColor(CARD)
            setPadding(dp(4), dp(6), dp(4), dp(6))
        }
        val rooms = listOf(
            "Control" to { showControl() },
            "Ideias" to { showIdeaHub() },
            "Memoria" to { showRoom("Aster Memory", "Conversa e consulta a memoria da Asteroid. Em construcao: depende do servico de memoria no MiniPC (MCP).") },
            "MCP" to { showRoom("MCP Studio", "Ver e editar as ferramentas do servidor MCP do MiniPC, com trava de seguranca. Em construcao: primeiro vamos renovar o servidor MCP com auditoria.") },
            "Backup" to { showRoom("BAKAI Backup", "Status dos backups, incluindo o pendrive de 8 GB. Em construcao: o pacote de backup v1 ja existe; esta tela vai mostrar as copias e datas.") }
        )
        for ((label, action) in rooms) {
            nav.addView(Button(this).apply {
                text = label
                textSize = 12f
                setTextColor(TEXT)
                setBackgroundColor(Color.TRANSPARENT)
                layoutParams = LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f)
                setOnClickListener { action() }
            })
        }
        root.addView(nav)
        setContentView(root)
        showControl()
    }

    private fun showRoom(title: String, body: String) {
        content.removeAllViews()
        content.addView(mascot(220))
        val c = card()
        c.addView(text(title, 22f, CYAN, bold = true))
        c.addView(text(body, 15f, MUTED))
        c.addView(text("Nada aqui e fingido: quando estiver pronto, esta tela mostra dados reais do MiniPC.", 13f, AMBER))
        content.addView(c)
    }

    // ---------- Idea Hub (local-first, custo zero) ----------
    //
    // Ideias e projetos ficam guardados no proprio celular
    // (SharedPreferences + JSON). Funciona sem MiniPC, sem internet
    // e sem nuvem paga. Sincronizar com o MiniPC e um passo futuro;
    // ate la, nada sai do aparelho.

    // Lista inicial aprovada pelo dono em 2026-12-30: projetos reais
    // encontrados ao esvaziar o BAKAI_XTRA (guardados em Projetos no
    // MiniPC) + o projeto principal. Entra uma unica vez, na primeira
    // abertura; depois disso o Idea Hub e totalmente do dono.
    private fun seedIdeasIfFirstRun() {
        if (prefs.contains(IDEA_PREFS_KEY)) return
        val now = System.currentTimeMillis()
        val seed = listOf(
            IdeaItem(UUID.randomUUID().toString(), "BAKAI ∞ Genesis",
                "Ecossistema BAKAI: app com Idea Hub primeiro, Asteroid depois que estiver funcional.",
                "Projeto", "Em andamento", now, now),
            IdeaItem(UUID.randomUUID().toString(), "AIAgent",
                "Projeto guardado em Projetos no MiniPC. Status a confirmar.", "Projeto", "Nova", now, now),
            IdeaItem(UUID.randomUUID().toString(), "BAKAII",
                "Projeto guardado em Projetos no MiniPC. Status a confirmar.", "Projeto", "Nova", now, now),
            IdeaItem(UUID.randomUUID().toString(), "Conversas IA",
                "Projeto guardado em Projetos no MiniPC. Status a confirmar.", "Projeto", "Nova", now, now),
            IdeaItem(UUID.randomUUID().toString(), "CristaoCoringa",
                "Projeto guardado em Projetos no MiniPC. Status a confirmar.", "Projeto", "Nova", now, now),
            IdeaItem(UUID.randomUUID().toString(), "NucleosCoop",
                "Projeto guardado em Projetos no MiniPC. Status a confirmar.", "Projeto", "Nova", now, now),
            IdeaItem(UUID.randomUUID().toString(), "playstation project",
                "Projeto guardado em Projetos no MiniPC. Status a confirmar.", "Projeto", "Nova", now, now),
            IdeaItem(UUID.randomUUID().toString(), "Preservados",
                "Projeto guardado em Projetos no MiniPC. Status a confirmar.", "Projeto", "Nova", now, now),
            IdeaItem(UUID.randomUUID().toString(), "WORKSPACE",
                "Projeto guardado em Projetos no MiniPC. Status a confirmar.", "Projeto", "Nova", now, now)
        )
        saveIdeas(seed)
    }

    private fun loadIdeas(): MutableList<IdeaItem> {
        seedIdeasIfFirstRun()
        val raw = prefs.getString(IDEA_PREFS_KEY, "[]") ?: "[]"
        val result = mutableListOf<IdeaItem>()
        try {
            val arr = JSONArray(raw)
            for (i in 0 until arr.length()) {
                val o = arr.optJSONObject(i) ?: continue
                val title = o.optString("title").trim()
                if (title.isEmpty()) continue
                result.add(
                    IdeaItem(
                        id = o.optString("id").ifBlank { UUID.randomUUID().toString() },
                        title = title,
                        description = o.optString("description"),
                        type = o.optString("type").takeIf { it in IDEA_TYPES } ?: IDEA_TYPES[0],
                        status = o.optString("status").takeIf { it in IDEA_STATUSES } ?: IDEA_STATUSES[0],
                        createdAt = o.optLong("created_at", 0L),
                        updatedAt = o.optLong("updated_at", 0L)
                    )
                )
            }
        } catch (e: Exception) {
            // Dado guardado corrompido: comeca vazio em vez de travar o app.
        }
        return result
    }

    private fun saveIdeas(items: List<IdeaItem>) {
        val arr = JSONArray()
        for (item in items) {
            arr.put(JSONObject().apply {
                put("id", item.id)
                put("title", item.title)
                put("description", item.description)
                put("type", item.type)
                put("status", item.status)
                put("created_at", item.createdAt)
                put("updated_at", item.updatedAt)
            })
        }
        prefs.edit().putString(IDEA_PREFS_KEY, arr.toString()).apply()
    }

    private fun formatDate(millis: Long): String =
        if (millis <= 0L) "data desconhecida"
        else SimpleDateFormat("dd/MM/yyyy 'às' HH:mm", Locale("pt", "BR")).format(Date(millis))

    private fun showIdeaHub() {
        content.removeAllViews()

        val header = card()
        header.addView(text("Idea Hub", 22f, CYAN, bold = true))
        header.addView(
            text(
                "Suas ideias e projetos, guardados neste celular. " +
                    "Funciona sem MiniPC, sem internet e sem custo. " +
                    "Depois a gente sincroniza com o MiniPC.",
                14f, MUTED
            )
        )
        val total = loadIdeas().size
        header.addView(
            text(
                when (total) {
                    0 -> "Nenhum item cadastrado ainda."
                    1 -> "1 item cadastrado."
                    else -> "$total itens cadastrados."
                },
                13f, AMBER
            )
        )
        header.addView(button("+ Nova ideia / projeto") { showIdeaEditor(null) })
        content.addView(header)

        val listContainer = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
        }

        val tools = card()
        tools.addView(text("Buscar", 13f, MUTED))
        val searchInput = inputField("Buscar por título ou descrição", ideaSearchQuery)
        tools.addView(searchInput)
        tools.addView(text("Filtrar por status", 13f, MUTED))

        val filterOptions = listOf("Todas") + IDEA_STATUSES
        val filterRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
        }
        val filterButtons = mutableListOf<Button>()
        fun refreshFilters() {
            for ((i, b) in filterButtons.withIndex()) {
                val isSelected = filterOptions[i] == ideaStatusFilter
                b.setBackgroundColor(if (isSelected) CYAN else BG)
                b.setTextColor(if (isSelected) BG else TEXT)
            }
        }
        for (option in filterOptions) {
            val b = Button(this).apply {
                text = option
                textSize = 13f
                layoutParams = LinearLayout.LayoutParams(
                    LinearLayout.LayoutParams.WRAP_CONTENT,
                    LinearLayout.LayoutParams.WRAP_CONTENT
                ).apply { marginEnd = dp(6) }
                setOnClickListener {
                    ideaStatusFilter = option
                    refreshFilters()
                    renderIdeaList(listContainer)
                }
            }
            filterButtons.add(b)
            filterRow.addView(b)
        }
        refreshFilters()
        tools.addView(HorizontalScrollView(this).apply { addView(filterRow) })
        content.addView(tools)

        content.addView(listContainer)
        renderIdeaList(listContainer)

        searchInput.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {}
            override fun afterTextChanged(s: Editable?) {
                ideaSearchQuery = s?.toString() ?: ""
                renderIdeaList(listContainer)
            }
        })
    }

    private fun renderIdeaList(container: LinearLayout) {
        container.removeAllViews()
        val all = loadIdeas()
        val query = ideaSearchQuery.trim().lowercase(Locale.ROOT)
        val filtered = all.filter { item ->
            (ideaStatusFilter == "Todas" || item.status == ideaStatusFilter) &&
                (query.isEmpty() ||
                    item.title.lowercase(Locale.ROOT).contains(query) ||
                    item.description.lowercase(Locale.ROOT).contains(query) ||
                    item.type.lowercase(Locale.ROOT).contains(query))
        }.sortedByDescending { it.updatedAt }

        if (all.isEmpty()) {
            val empty = card()
            empty.addView(text("Ainda não tem nada aqui — e tudo bem.", 16f, TEXT, bold = true))
            empty.addView(
                text(
                    "Este é o seu caderno de ideias e projetos. Toque em " +
                        "\"+ Nova ideia / projeto\" aí em cima e cadastre a primeira: " +
                        "um título, uma descrição curta e o status. Fica salvo " +
                        "neste celular, mesmo fechando o app.",
                    14f, MUTED
                )
            )
            container.addView(empty)
            return
        }

        if (filtered.isEmpty()) {
            val none = card()
            none.addView(text("Nada encontrado com essa busca/filtro.", 15f, TEXT, bold = true))
            none.addView(text("Tente outra palavra ou limpe o filtro para ver tudo.", 14f, MUTED))
            none.addView(secondaryButton("Limpar busca e filtro") {
                ideaSearchQuery = ""
                ideaStatusFilter = "Todas"
                showIdeaHub()
            })
            container.addView(none)
            return
        }

        for (item in filtered) {
            val c = card()
            c.isClickable = true
            c.setOnClickListener { showIdeaEditor(item) }
            val statusColor = when (item.status) {
                "Nova" -> AMBER
                "Em andamento" -> CYAN
                "Pausada" -> MUTED
                else -> TEXT
            }
            c.addView(text(item.title, 17f, TEXT, bold = true))
            c.addView(text("${item.type} • ${item.status}", 13f, statusColor, bold = true))
            c.addView(
                text(
                    if (item.description.isBlank()) "(sem descrição)" else item.description,
                    14f, MUTED
                )
            )
            c.addView(text("Atualizado em ${formatDate(item.updatedAt)} • toque para ver / editar", 12f, MUTED))
            container.addView(c)
        }
    }

    /** Tela de ver/editar um item; [existing] nulo = cadastrar novo. */
    private fun showIdeaEditor(existing: IdeaItem?) {
        content.removeAllViews()
        var selectedType = existing?.type?.takeIf { it in IDEA_TYPES } ?: IDEA_TYPES[0]
        var selectedStatus = existing?.status?.takeIf { it in IDEA_STATUSES } ?: IDEA_STATUSES[0]

        val c = card()
        c.addView(
            text(
                if (existing == null) "Nova ideia / projeto" else "Ver / editar",
                22f, CYAN, bold = true
            )
        )
        if (existing != null) {
            c.addView(
                text(
                    "Criado em ${formatDate(existing.createdAt)} • " +
                        "Atualizado em ${formatDate(existing.updatedAt)}",
                    12f, MUTED
                )
            )
        }

        c.addView(text("Título *", 13f, MUTED))
        val titleInput = inputField("Ex.: Controle da casa pelo celular", existing?.title ?: "")
        c.addView(titleInput)

        c.addView(text("Descrição curta", 13f, MUTED))
        val descInput = inputField(
            "Para que serve? Qual é o próximo passo?",
            existing?.description ?: "",
            multiline = true
        )
        c.addView(descInput)

        c.addView(text("Tipo", 13f, MUTED))
        c.addView(choiceRow(IDEA_TYPES, { selectedType }) { selectedType = it })

        c.addView(text("Status", 13f, MUTED))
        c.addView(choiceRow(IDEA_STATUSES, { selectedStatus }) { selectedStatus = it })

        c.addView(button(if (existing == null) "Salvar" else "Salvar alterações") {
            val title = titleInput.text.toString().trim()
            if (title.isEmpty()) {
                toast("Dê um título para salvar.")
                return@button
            }
            val description = descInput.text.toString().trim()
            val now = System.currentTimeMillis()
            val items = loadIdeas()
            if (existing == null) {
                items.add(
                    IdeaItem(
                        id = UUID.randomUUID().toString(),
                        title = title,
                        description = description,
                        type = selectedType,
                        status = selectedStatus,
                        createdAt = now,
                        updatedAt = now
                    )
                )
                toast("Salvo no Idea Hub.")
            } else {
                val updated = existing.copy(
                    title = title,
                    description = description,
                    type = selectedType,
                    status = selectedStatus,
                    updatedAt = now
                )
                val index = items.indexOfFirst { it.id == existing.id }
                if (index >= 0) items[index] = updated else items.add(updated)
                toast("Alterações salvas.")
            }
            saveIdeas(items)
            showIdeaHub()
        })

        c.addView(secondaryButton("Voltar para a lista") { showIdeaHub() })

        if (existing != null) {
            c.addView(button("Excluir este item") {
                AlertDialog.Builder(this)
                    .setTitle("Excluir este item?")
                    .setMessage("\"${existing.title}\" será apagado deste celular. Isso não tem desfazer.")
                    .setPositiveButton("Excluir") { _, _ ->
                        val items = loadIdeas()
                        items.removeAll { it.id == existing.id }
                        saveIdeas(items)
                        toast("Excluído.")
                        showIdeaHub()
                    }
                    .setNegativeButton("Cancelar", null)
                    .show()
            }.apply {
                setBackgroundColor(RED)
                setTextColor(BG)
            })
        }
        content.addView(c)

        val note = card()
        note.addView(
            text(
                "Guardado só neste celular por enquanto (sem nuvem, custo zero). " +
                    "Sincronizar com o MiniPC é o próximo passo, quando você quiser.",
                13f, MUTED
            )
        )
        content.addView(note)
    }

    // ---------- BAKAI Control ----------

    private fun showControl() {
        content.removeAllViews()
        content.addView(mascot())
        val c = card()
        c.addView(text("BAKAI Control", 22f, CYAN, bold = true))
        c.addView(text("Painel do MiniPC (servidor central 24h) via Tailscale.", 14f, MUTED))

        val serverInput = EditText(this).apply {
            setText(prefs.getString("server_url", DEFAULT_SERVER))
            setTextColor(TEXT)
            setHintTextColor(MUTED)
            hint = "Endereco do MiniPC"
            textSize = 14f
        }
        c.addView(text("Endereco do servidor", 13f, MUTED))
        c.addView(serverInput)

        val status = text("Toque em Atualizar para consultar o MiniPC.", 15f, TEXT)
        c.addView(button("Atualizar status") {
            val url = serverInput.text.toString().trim().trimEnd('/')
            prefs.edit().putString("server_url", url).apply()
            status.text = "Consultando o MiniPC..."
            fetchStatus(url) { result -> status.text = result }
        })
        c.addView(status)
        content.addView(c)

        val help = card()
        help.addView(text("Como funciona", 17f, AMBER, bold = true))
        help.addView(
            text(
                "O app pergunta ao MiniPC, pela rede privada Tailscale, como ele esta: " +
                    "discos, tempo ligado e andamento da limpeza. Se o servico ainda nao " +
                    "estiver instalado no MiniPC, o app mostra isso com honestidade, " +
                    "sem inventar numeros.",
                14f, MUTED
            )
        )
        content.addView(help)
    }

    private fun fetchStatus(baseUrl: String, onResult: (String) -> Unit) {
        thread {
            val result = try {
                val conn = URL("$baseUrl/status").openConnection() as HttpURLConnection
                conn.connectTimeout = 6000
                conn.readTimeout = 6000
                conn.requestMethod = "GET"
                if (conn.responseCode != 200) {
                    "MiniPC respondeu, mas com erro ${conn.responseCode}. O servico de status pode nao estar instalado ainda."
                } else {
                    val body = conn.inputStream.bufferedReader().readText()
                    formatStatus(JSONObject(body))
                }
            } catch (e: Exception) {
                "MiniPC nao alcancado em $baseUrl.\n\n" +
                    "Confira: 1) Tailscale ligado no celular; 2) MiniPC ligado; " +
                    "3) servico de status instalado no MiniPC (server/bakai-status.ps1)."
            }
            runOnUiThread { onResult(result) }
        }
    }

    private fun gb(bytes: Long): String = "%.1f GB".format(bytes / 1_073_741_824.0)

    private fun formatStatus(j: JSONObject): String {
        val sb = StringBuilder()
        sb.appendLine("MiniPC: ${j.optString("hostname", "?")}")
        sb.appendLine("Status: ${j.optString("status", "?")}")
        val uptimeH = j.optLong("uptime_seconds", -1) / 3600
        if (uptimeH >= 0) sb.appendLine("Tempo ligado: ${uptimeH}h")
        val disks = j.optJSONArray("disks")
        if (disks != null) {
            for (i in 0 until disks.length()) {
                val d = disks.getJSONObject(i)
                sb.appendLine(
                    "Disco ${d.optString("name")}: ${gb(d.optLong("free_bytes"))} livres " +
                        "de ${gb(d.optLong("total_bytes"))}"
                )
            }
        }
        val cleanup = j.optJSONObject("cleanup")
        if (cleanup != null) {
            sb.appendLine(
                "Limpeza BAKAI: ${cleanup.optInt("files_compared")} arquivos comparados" +
                    if (cleanup.optBoolean("running")) " (rodando)" else ""
            )
        }
        sb.appendLine("Atualizado em: ${j.optString("timestamp", "?")}")
        return sb.toString().trim()
    }
}
