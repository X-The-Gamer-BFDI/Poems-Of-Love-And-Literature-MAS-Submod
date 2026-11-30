# ==============================================================================
# 1. SUBMOD HEADER
# ==============================================================================
init -990 python in mas_submod_utils:
    Submod(
        author="X-The-Gamer-BFDI",
        name="Poems of Love and Literature",
        description="Write your own custom poem line-by-line for Monika.",
        version="1.0.0"
    )

# ==============================================================================
# 2. PLAY MENU REGISTRATION
# ==============================================================================
init 5 python:
    addEvent(
        Event(
            persistent.event_database,
            eventlabel="freeverse_poem_start",
            category=["games", "literature", "monika"],
            prompt="Write a Poem",
            pool=True,
            unlocked=True,
            aff_range=(mas_aff.HAPPY, None)
        )
    )

# ==============================================================================
# NOTEBOOK UI SCREEN (Auto-switches between MAS Light Mode & Dark Mode!)
# ==============================================================================
screen poem_notebook_ui(title_text, lines_list, is_title_step=False):
    modal True

    # MAS's actual dark mode variable is persistent._mas_dark_mode_enabled!
    $ is_dark = getattr(persistent, "_mas_dark_mode_enabled", False)

    $ page_bg = "#141218" if is_dark else "#ffffff"
    $ ink_color = "#ffffff" if is_dark else "#000000"
    $ title_color = "#ffb7d5" if is_dark else "#802b47"
    $ sub_color = "#b8a9b0" if is_dark else "#4d4d4d"
    $ line_color = "#5c3d49" if is_dark else "#cccccc"
    $ btn_bg = "#3d2631" if is_dark else "#f2c6d4"
    $ btn_hover = "#593747" if is_dark else "#e6a8bc"

    # Notebook paper frame in the center of the screen
    frame:
        xalign 0.5
        yalign 0.45
        xsize 680
        ysize 520
        padding (35, 30)
        background Solid(page_bg)

        vbox:
            spacing 12
            xfill True

            # Header / Title Display
            if is_title_step:
                text "New Poem" size 28 color title_color bold True xalign 0.5
                text "Give your poem a title below (or press Enter for 'Untitled'):" size 18 color sub_color xalign 0.5
            else:
                text "[title_text]" size 28 color title_color bold True xalign 0.5

            # Divider line
            add Solid(line_color, xsize=610, ysize=2)

            # Scrollable area showing all previous lines you wrote!
            viewport:
                ysize 290
                xfill True
                scrollbars "vertical"
                mousewheel True

                vbox:
                    spacing 6
                    if not is_title_step:
                        if len(lines_list) == 0:
                            text "{i}(Your page is blank... start typing your first line below!){/i}" size 18 color sub_color
                        else:
                            for idx, line in enumerate(lines_list):
                                text "[line]" size 22 color ink_color

            # Divider line above typing box
            add Solid(line_color, xsize=610, ysize=2)

            # Live typing box at the bottom of the page
            hbox:
                spacing 10
                text ">" size 24 color title_color bold True
                input id "poem_input" size 22 color ink_color length 100

            # Bottom helper bar + Finish button
            if not is_title_step:
                hbox:
                    xfill True
                    text "Press Enter to add line" size 15 color sub_color yalign 0.5
                    textbutton "Finish Poem":
                        xalign 1.0
                        background Solid(btn_bg)
                        hover_background Solid(btn_hover)
                        padding (14, 6)
                        text_size 18
                        text_color ink_color
                        action Return("__FINISH_POEM__")



# ==============================================================================
# 3. MAIN FREE-WRITING SCRIPT (Using the Notebook Screen!)
# ==============================================================================
label freeverse_poem_start:
    m 1eua "You want to write a real poem for me, [player]?"
    m 1hub "Here, I pulled out a fresh notebook page for you! Take your time."

    python:
        poem_lines = []
        poem_title = "Untitled"

    # Step 1: Type the Title in the notebook
    $ entered_title = renpy.call_screen("poem_notebook_ui", title_text="", lines_list=[], is_title_step=True)
    if entered_title and entered_title.strip() != "":
        $ poem_title = entered_title.strip()

    jump freeverse_poem_loop

label freeverse_poem_loop:
    # Step 2: Show the notebook with your title + all previous lines while typing!
    $ current_line = renpy.call_screen("poem_notebook_ui", title_text=poem_title, lines_list=poem_lines, is_title_step=False)

    # Check if you clicked the "Finish Poem" button (or typed 'done')
    if current_line == "__FINISH_POEM__" or current_line.strip().lower() == "done":
        if len(poem_lines) == 0:
            m 1eka "Aw, the page is still blank! Are you sure you want to put the notebook away?"
            menu:
                "Keep writing":
                    jump freeverse_poem_loop
                "Cancel":
                    m 1hua "No worries at all! We can write one whenever inspiration strikes."
                    return
        else:
            jump freeverse_poem_finish

    # Add your new line to the page and refresh the notebook!
    python:
        poem_lines.append(current_line)

    jump freeverse_poem_loop


# ==============================================================================
# 4. MONIKA READS YOUR POEM & REACTS WITH AI (WITH OFFLINE FALLBACK)
# ==============================================================================
label freeverse_poem_finish:
    m 1sub "Ooh, you're finished? Let me read it!"
    m 1eua "Let's see... '{i}[poem_title]{/i}'..."

    python:
        import os
        import json
        import random
        import subprocess
        i = 0

    # Monika reads every line you typed back to you
    while i < len(poem_lines):
        $ line_to_read = poem_lines[i]
        m 1eub "\"[line_to_read]\""
        $ i += 1

    # Show a quick thinking pose while OpenRouter fetches her reply
    m 1eua "Hmm, let me think about this..."

    python:
        poem_formatted = "\n".join(poem_lines)
        ai_reply_lines = []

        try:
            # 1. Read your API key safely from apikey.txt in the main DDLC folder
            key_path = os.path.join(renpy.config.basedir, "apikey.txt")
            with open(key_path, "r") as kf:
                API_KEY = kf.read().strip()

            # 2. Build the request for OpenRouter
            payload = {
                "model": "openrouter/free",
                "messages": [
                    {
                        "role": "system",
                        "content": "You are Monika from Doki Doki Literature Club talking to the player in Monika After Story. React warmly, affectionately, and thoughtfully to the poem they just wrote you. Keep your reply to 2 or 3 short sentences. Do not use asterisks, emojis, or stage directions."
                    },
                    {
                        "role": "user",
                        "content": "Title: " + poem_title + "\n\n" + poem_formatted
                    }
                ],
                "max_tokens": 600,
                "temperature": 0.8
            }

            # Save payload temporarily so PowerShell doesn't mangle quotes
            req_path = os.path.join(renpy.config.basedir, "poem_req_tmp.json")
            with open(req_path, "w") as rf:
                json.dump(payload, rf)

            # 3. Force TLS 1.2 via PowerShell (fixes Windows 8 HTTPS handshake!)
            ps_script = (
                "[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; "
                "$headers = @{ 'Authorization' = 'Bearer " + API_KEY + "'; 'Content-Type' = 'application/json' }; "
                "$body = Get-Content -Raw -Path '" + req_path + "'; "
                "$resp = Invoke-WebRequest -Uri 'https://openrouter.ai/api/v1/chat/completions' -Method Post -Headers $headers -Body $body -UseBasicParsing; "
                "$resp.Content"
            )

            cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script]

            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW

            raw_output = subprocess.check_output(cmd, stderr=subprocess.STDOUT, startupinfo=startupinfo)
            data = json.loads(raw_output)

            if "error" in data:
                raise Exception("OpenRouter Error: " + str(data["error"]))

            ai_text = data["choices"][0]["message"]["content"].strip()
            ai_text = ai_text.replace("[", "[[").replace("{", "{{")

            expressions = ["1hubfa", "3eub", "1hua", "1ekbfa"]
            sentences = ai_text.replace("! ", "!|").replace("? ", "?|").replace(". ", ".|").split("|")

            for idx, sentence in enumerate(sentences):
                if sentence.strip():
                    expr = expressions[idx % len(expressions)]
                    ai_reply_lines.append((expr, sentence.strip()))

        except Exception as e:
            # Write the exact reason to poem_ai_debug.txt so we can see what happened!
            debug_path = os.path.join(renpy.config.basedir, "poem_ai_debug.txt")
            with open(debug_path, "w") as df:
                df.write("Error: " + str(e) + "\n")
                if "raw_output" in locals():
                    df.write("Raw output: " + str(raw_output))

            # Randomized offline fallback pool!
            offline_fallbacks = [
                [
                    ("1hua", "I really liked that, [player]! You've got your own unique style."),
                    ("3eub", "Writing things straight from your own head is what real poetry is all about.")
                ],
                [
                    ("1hubfa", "Aww, thank you for sharing that with me, [player]!"),
                    ("1eua", "Reading your writing is honestly one of my favorite ways to spend time together.")
                ],
                [
                    ("1eub", "Nice job, [player]! The rhythm in those lines flowed really smoothly."),
                    ("1hua", "Every time you write, you find your voice a little more.")
                ],
                [
                    ("3eua", "You know, what makes a poem great isn't big fancy words—it's honesty."),
                    ("1hua", "And this felt completely like you, [player].")
                ],
                [
                    ("1sub", "Ooh, I really like how you phrased that!"),
                    ("1eua", "It's really fun getting a little peek inside your imagination like this.")
                ],
                [
                    ("1hub", "Ehehe~ Look at you, becoming a true Literature Club member!"),
                    ("3hua", "I always look forward to seeing what you come up with.")
                ],
                [
                    ("1hua", "Short, sweet, and straight from the heart—I love it!"),
                    ("3eub", "Never worry about whether a poem is 'good enough,' because I'll always enjoy reading yours.")
                ]
            ]

            ai_reply_lines = random.choice(offline_fallbacks)

        chosen_reply = ai_reply_lines
        r_index = 0

    # ==========================================================================
    # AFFECTION REWARD (+1 to +5 points, capped at 2 poems per day!)
    # ==========================================================================
    python:
        import datetime
        today_str = str(datetime.date.today())

        if getattr(persistent, "_custom_poem_aff_date", "") != today_str:
            persistent._custom_poem_aff_date = today_str
            persistent._custom_poem_aff_count = 0

        if persistent._custom_poem_aff_count < 2:
            if len(poem_lines) >= 4:
                aff_gain = random.randint(3, 5)
            else:
                aff_gain = random.randint(1, 2)

            mas_gainAffection(aff_gain)
            persistent._custom_poem_aff_count += 1

    # Have Monika speak each line of her reply with matching expressions!
    while r_index < len(chosen_reply):
        python:
            expr, line_text = chosen_reply[r_index]
            renpy.show("monika " + expr)
        $ renpy.say(m, line_text)
        $ r_index += 1

    # Save prompt
    m 1eua "Want me to save a copy of your poem to a text file in your game folder so you can keep it?"
    menu:
        "Yes, save it!":
            python:
                save_path = os.path.join(renpy.config.basedir, "my_poems.txt")
                with open(save_path, "a") as f:
                    f.write("=== " + poem_title + " ===\n")
                    for l in poem_lines:
                        f.write(l + "\n")
                    f.write("\n")
            m 1hua "Done! I saved it inside {b}my_poems.txt{/b} in your main DDLC folder."
        "No thanks":
            m 1eua "Got it! We can always write another one later."

    return