from pathlib import Path
base=Path("game")
native=base/"native_voice"
pkg=native/"src/main/java/com/ironsector/echo"
kotlin=r'''package com.ironsector.echo

import android.app.Activity
import android.net.Uri
import com.google.ai.edge.litertlm.Engine
import com.google.ai.edge.litertlm.EngineConfig
import com.google.ai.edge.litertlm.Conversation
import com.google.ai.edge.litertlm.ConversationConfig
import com.google.ai.edge.litertlm.Contents
import java.io.File

/** Port of AI CORE's local Gemma/LiteRT conversation engine to ECHO. */
class CoreBrain(private val activity: Activity) {
    private val model = File(activity.filesDir, "ai-core-gemma3-1b-int4.litertlm")
    private var engine: Engine? = null
    private var conversation: Conversation? = null
    private var turns = 0
    fun available(): Boolean = model.isFile && model.length() > 400L * 1024 * 1024
    fun importModel(uri: Uri): String {
        val temp = File(activity.filesDir, "ai-core-import.tmp")
        try {
            require(activity.filesDir.usableSpace > 700L * 1024 * 1024) { "Espace libre insuffisant." }
            activity.contentResolver.openInputStream(uri).use { input ->
                requireNotNull(input)
                temp.outputStream().buffered().use { out ->
                    val buffer = ByteArray(1024 * 1024)
                    var total = 0L
                    while (true) {
                        val n = input.read(buffer)
                        if (n < 0) break
                        total += n
                        require(total <= 800L * 1024 * 1024) { "Fichier trop volumineux." }
                        out.write(buffer,0,n)
                    }
                }
            }
            require(temp.length() > 400L * 1024 * 1024) { "Modele incomplet." }
            close()
            require(temp.renameTo(model)) { "Impossible d'enregistrer le modele." }
            return "AI CORE installe. Dis Jarvis suivi de ta question."
        } catch (e: Exception) {
            return "Import du modele impossible. Choisis Gemma 3 1B LiteRT."
        } finally { temp.delete() }
    }
    fun close() {
        runCatching { conversation?.close() }
        runCatching { engine?.close() }
        conversation = null
        engine = null
        turns = 0
    }
    fun answer(question: String, context: String): String {
        if (!available()) return "AI CORE attend son modele Gemma. Dis installer Jarvis pour choisir le fichier."
        return try {
            if (engine == null) {
                val e = Engine(EngineConfig(modelPath = model.absolutePath))
                try { e.initialize() } catch (t: Throwable) { runCatching { e.close() }; throw t }
                engine = e
            }
            if (conversation == null || turns >= 5) {
                conversation?.close()
                conversation = engine!!.createConversation(ConversationConfig(
                    systemInstruction = Contents.of("Tu es ECHO, robot allie du jeu fictif IRON SECTOR VR, propulse par AI CORE JARVIS 2.0. Reponds en francais en une ou deux phrases courtes. Ne pretends pas avoir execute une action. Aucun acces aux comptes, fichiers ou commandes administratives. Explique seulement le jeu et reponds aux questions.")
                ))
                turns = 0
            }
            val answer = conversation!!.sendMessage("Etat du jeu (lecture seule): "+context.take(350)+"\nQuestion du joueur: "+question.take(500)).toString().trim()
            turns++
            answer.take(360).ifBlank { "Je n'ai pas de reponse." }
        } catch (e: Exception) {
            close()
            "AI CORE indisponible sur cet appareil. Les commandes de jeu restent utilisables."
        } catch (e: LinkageError) {
            close()
            "Le moteur IA n'est pas compatible avec cet appareil."
        }
    }
}
'''
(pkg/"CoreBrain.kt").write_text(kotlin)
def patch(path,old,new):
    s=path.read_text()
    if s.count(old)!=1: raise RuntimeError("Unexpected source: "+str(path)+" "+old[:100])
    path.write_text(s.replace(old,new,1))
gradle=native/"build.gradle"
patch(gradle,"plugins { id 'com.android.library' version '8.7.3' }","plugins { id 'com.android.library' version '8.7.3'; id 'org.jetbrains.kotlin.android' version '2.4.0' }")
patch(gradle,"    implementation 'com.alphacephei:vosk-android:0.3.47'","    implementation 'com.alphacephei:vosk-android:0.3.47'\n    implementation 'com.google.ai.edge.litertlm:litertlm-android:0.18.0'\n    implementation 'org.jetbrains.kotlin:kotlin-stdlib:2.4.0'")
with gradle.open("a") as f: f.write("\nkotlin { compilerOptions { jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17) } }\n")
export=base/"addons/echo_voice/export_plugin.gd"
patch(export,'["com.alphacephei:vosk-android:0.3.47"]','["com.alphacephei:vosk-android:0.3.47","com.google.ai.edge.litertlm:litertlm-android:0.18.0","org.jetbrains.kotlin:kotlin-stdlib:2.4.0"]')
java=pkg/"EchoVoice.java"
patch(java,"import android.app.Activity;","""import android.app.Activity;
import android.content.Intent;
import android.speech.tts.TextToSpeech;
import java.util.Locale;
import java.text.Normalizer;""")
patch(java,"    private Model model;","""    private Model model;
    private CoreBrain core;
    private TextToSpeech tts;
    private volatile boolean ttsReady = false;
    private volatile boolean importing = false;
    private volatile String context = "";
    private static final int CORE_PICKER = 7134;
    @UsedByGodot public void setGameContext(String value) { context = value == null ? "" : value.substring(0, Math.min(350,value.length())); }
    private CoreBrain brain() {
        if (core == null) core = new CoreBrain(getActivity());
        return core;
    }
    private void speak(String text) {
        Activity a = getActivity();
        if (a == null) return;
        a.runOnUiThread(() -> {
            if (tts == null) {
                tts = new TextToSpeech(a, code -> {
                    if (code == TextToSpeech.SUCCESS && tts != null) {
                        ttsReady = tts.setLanguage(Locale.FRANCE) >= TextToSpeech.LANG_AVAILABLE;
                        if (ttsReady) tts.speak(text,TextToSpeech.QUEUE_FLUSH,null,"echo-core");
                    }
                });
            } else if (ttsReady) tts.speak(text,TextToSpeech.QUEUE_FLUSH,null,"echo-core");
        });
    }
    private void chooseCoreModel() {
        Activity a = getActivity();
        if (a == null) return;
        a.runOnUiThread(() -> {
            try {
                Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType("*/*");
                a.startActivityForResult(intent,CORE_PICKER);
            } catch (Exception e) { result.set("chat:Selecteur de fichiers indisponible sur ce casque."); }
        });
    }
    @Override public void onMainActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode != CORE_PICKER || resultCode != Activity.RESULT_OK || data == null || data.getData() == null) return;
        importing = true;
        final android.net.Uri uri = data.getData();
        worker.execute(() -> {
            try {
                String text = brain().importModel(uri);
                result.set("chat:"+text);
                speak(text);
            } catch (Exception | LinkageError e) { result.set("chat:Import AI CORE impossible."); }
            finally { importing = false; }
        });
    }
    @UsedByGodot public boolean coreImporting() { return importing; }""")
patch(java,'if (!status.equals("ready") || busy || pcm == null','if (!status.equals("ready") || busy || importing || pcm == null')
patch(java,"new Recognizer(model,16000.0f,GRAMMAR)","new Recognizer(model,16000.0f)")
patch(java,"""                switch (recognized.toString().trim()) {
                    case "suis moi": command="follow"; break;
                    case "reste ici": command="hold"; break;
                    case "lampe": command="light"; break;
                    case "bilan": command="status"; break;
                }""","""                String phrase = recognized.toString().trim();
                String normalized = Normalizer.normalize(phrase,Normalizer.Form.NFD).replaceAll("\\p{M}","").toLowerCase(Locale.ROOT);
                switch (normalized) {
                    case "suis moi": case "echo suis moi": command="follow"; break;
                    case "reste ici": case "echo reste ici": command="hold"; break;
                    case "lampe": case "echo lampe": command="light"; break;
                    case "bilan": case "echo bilan": command="status"; break;
                    case "installer jarvis": case "installe jarvis":
                        chooseCoreModel();
                        command="chat:Choisis le fichier Gemma 3 1B LiteRT.";
                        break;
                    default:
                        if (!phrase.isEmpty()) {
                            String answer = brain().answer(phrase,context);
                            command = "chat:"+answer;
                            speak(answer);
                        }
                }""".replace(r'"\p{M}"',r'"\\p{M}"'))
bridge=base/"voice_bridge.gd"
patch(bridge,'return engine != null and engine.state() == "ready" and not busy','return engine != null and engine.state() == "ready" and not busy and not engine.coreImporting()')
patch(bridge,'busy = engine.recognize(audio)','engine.setGameContext("Vie %d | Energie %d | Credits %d | Mecha %d" % [game.hp,game.ammo,game.city_reward,game.mech_id])\n\tbusy = engine.recognize(audio)')
patch(bridge,'game.ally.command(result)','if result.begins_with("chat:"):\n\t\t\t\tgame.ally.reply = "AI CORE / ECHO : " + result.substr(5)\n\t\t\telse:\n\t\t\t\tgame.ally.command(result)')
patch(bridge,'var next := "ECHO : Y pour parler (hors ligne)"','var next := "AI CORE / ECHO : Y pour parler | installer Jarvis pour importer Gemma"')
patch(bridge,'elif busy: next = "ECHO : analyse locale..."','elif engine.coreImporting(): next = "AI CORE : import du modele..."\n\telif busy: next = "AI CORE : analyse locale..."')
# Label the existing allied bot.
patch(base/"ally.gd",'"ECHO / ALLIE"','"ECHO / AI CORE"')
print("AI CORE VOICE: reused Gemma/LiteRT engine, Vosk unrestricted local recognition, model picker, TTS and captions; solo only")
