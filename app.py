import os
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from groq import (
    APIConnectionError,
    APIError,
    AuthenticationError,
    Groq,
    NotFoundError,
    RateLimitError,
)

load_dotenv()

APP_TITLE = "Mobile Phone Technology | Maintenance & Study Buddy"
DEFAULT_MODEL = "llama-3.3-70b-versatile"
MODEL_FALLBACKS = (
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
)
SYSTEM_INSTRUCTIONS = """You are a careful mobile-phone maintenance and technology study assistant. Give practical, clearly ordered, device-aware explanations. Distinguish likely causes from confirmed facts and ask for missing details when necessary. Never advise opening or puncturing a battery, bypassing safety/security protections, or attempting hazardous repairs. If a battery is swollen, a device is unusually hot, smoking, or has liquid damage, prioritize stopping use, disconnecting power if safe, and contacting a qualified repair professional. Do not claim to have diagnosed hardware with certainty. For study questions, explain concepts at the learner's level and include a short example or self-check when useful."""

MAINTENANCE_TIPS = [
    {
        "category": "Battery and charging",
        "title": "Keep charging temperatures moderate",
        "detail": "Charge the phone in a cool, dry, ventilated place. If it becomes unusually hot, unplug it if safe, stop demanding tasks, and let it cool naturally. Do not put it in a refrigerator or freezer. A swollen battery needs professional service; do not press or puncture it.",
    },
    {
        "category": "Battery and charging",
        "title": "Check the charging path safely",
        "detail": "Try a known-good, compatible cable and power adapter, then inspect the outside of the port for visible lint or damage. Do not insert metal tools or liquids into the port. If the connector is loose, burnt, or wet, stop charging and seek repair.",
    },
    {
        "category": "Screen and handling",
        "title": "Protect the display from pressure and impact",
        "detail": "Use a well-fitted case and screen protector, and avoid carrying the phone where keys or heavy objects can press against it. Clean the screen with a soft microfiber cloth; avoid spraying cleaner directly onto the phone.",
    },
    {
        "category": "Storage and performance",
        "title": "Maintain free storage",
        "detail": "Review storage settings, remove downloads you no longer need, and back up photos before deleting local copies. Keep some storage available for updates and temporary files. Avoid unknown 'cleaner' apps that request excessive permissions.",
    },
    {
        "category": "Software and security",
        "title": "Install updates from trusted settings",
        "detail": "Install operating-system and app updates through the phone's built-in settings or official app store. Back up important data first, use a trusted network, and keep enough battery or connect to a reliable charger during a major update.",
    },
    {
        "category": "Software and security",
        "title": "Review app permissions",
        "detail": "Periodically check which apps can use your location, camera, microphone, contacts, and files. Revoke permissions an app does not need, and uninstall apps you no longer use.",
    },
    {
        "category": "Connectivity",
        "title": "Refresh connections methodically",
        "detail": "For a temporary Wi-Fi or mobile-network issue, toggle the affected connection off and on, then restart the phone if needed. Check airplane mode, coverage, and any carrier outage before resetting network settings, which can remove saved networks.",
    },
    {
        "category": "Backup and data",
        "title": "Verify backups before repairs or resets",
        "detail": "Use the phone maker's or a trusted provider's backup feature, then confirm that recent photos, contacts, and important files are present in the backup account. A factory reset erases local data and should only be a last resort after verification.",
    },
]


class MissingAPIKeyError(Exception):
    """Raised when the Groq assistant is requested without configuration."""


def groq_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key or api_key == "your_groq_api_key":
        raise MissingAPIKeyError(
            "AI features need GROQ_API_KEY. Add it as an environment variable in Render (or locally in an untracked .env file), then restart the app."
        )
    return Groq(api_key=api_key)


def get_ai_response(messages: list[dict[str, str]], *, temperature: float = 0.4) -> str:
    model = os.getenv("GROQ_MODEL", "").strip() or DEFAULT_MODEL
    client = groq_client()

    def request(target_model: str) -> Any:
        return client.chat.completions.create(
            model=target_model,
            messages=[{"role": "system", "content": SYSTEM_INSTRUCTIONS}, *messages],
            temperature=temperature,
            max_tokens=1200,
        )

    try:
        response = request(model)
    except NotFoundError:
        candidates = list(MODEL_FALLBACKS)
        try:
            candidates.extend(
                listed.id
                for listed in client.models.list().data
                if getattr(listed, "id", None)
            )
        except Exception:
            candidates = list(MODEL_FALLBACKS)

        tried = {model}
        for candidate in candidates:
            if candidate in tried:
                continue
            tried.add(candidate)
            try:
                response = request(candidate)
                break
            except (NotFoundError,):
                continue
            except APIConnectionError:
                raise RuntimeError(
                    "Could not connect to Groq. Check the service/network and try again."
                )
            except AuthenticationError:
                raise RuntimeError(
                    "Groq rejected the configured API credentials. Verify GROQ_API_KEY in Render's environment settings."
                )
            except RateLimitError:
                raise RuntimeError(
                    "Groq rate limit or quota reached. Wait and try again, or check the Groq account limits."
                )
            except APIError as exc:
                status = getattr(exc, "status_code", None)
                if status in (400, 404):
                    continue
                if status is not None and status >= 500:
                    raise RuntimeError(
                        "Groq is temporarily unavailable. Please try again shortly."
                    )
                raise RuntimeError(
                    "Groq could not complete the request. Verify GROQ_MODEL and try again."
                )
        else:
            raise RuntimeError(
                f"The configured Groq model `{model}` is unavailable. Set GROQ_MODEL to a model enabled for your account."
            )
    except MissingAPIKeyError:
        raise
    except APIConnectionError as exc:
        raise RuntimeError("Could not connect to Groq. Check the service/network and try again.") from exc
    except AuthenticationError:
        raise RuntimeError(
            "Groq rejected the configured API credentials. Verify GROQ_API_KEY in Render's environment settings."
        )
    except RateLimitError:
        raise RuntimeError(
            "Groq rate limit or quota reached. Wait and try again, or check the Groq account limits."
        )
    except APIError as exc:
        status = getattr(exc, "status_code", None)
        if status == 404:
            raise RuntimeError(
                f"The configured Groq model `{model}` is unavailable. Set GROQ_MODEL to a model enabled for your account."
            ) from exc
        if status is not None and status >= 500:
            raise RuntimeError("Groq is temporarily unavailable. Please try again shortly.") from exc
        raise RuntimeError(
            "Groq could not complete the request. Verify GROQ_MODEL and try again."
        ) from exc

    if not response.choices or not response.choices[0].message.content:
        raise RuntimeError("Groq returned an empty response. Please try again.")
    return response.choices[0].message.content.strip()


def show_ai_error(error: Exception) -> None:
    st.error(str(error))


def apply_modern_theme() -> None:
    st.markdown(
        """
        <style>
        :root {
            --accent: #5b7cfa;
            --accent-dark: #405cf5;
            --ink: #172033;
            --muted: #68738a;
            --surface: #ffffff;
            --soft: #f4f7fb;
        }
        .stApp {
            background: linear-gradient(135deg, #f7f9fd 0%, #eef3ff 100%);
            color: var(--ink);
        }
        [data-testid="stSidebar"] {
            background: #111827;
            border-right: 1px solid rgba(255,255,255,.08);
        }
        [data-testid="stSidebar"] * {
            color: #f8fafc;
        }
        [data-testid="stSidebar"] [data-testid="stAlert"] {
            background: rgba(255,255,255,.07);
            border: 1px solid rgba(255,255,255,.12);
        }
        [data-testid="stHeader"] {
            background: transparent;
        }
        [data-testid="stToolbar"] {
            background: transparent;
        }
        .block-container {
            max-width: 1180px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        h1, h2, h3 {
            color: var(--ink);
            letter-spacing: -.02em;
        }
        [data-testid="stTabs"] [role="tablist"] {
            gap: .5rem;
            background: rgba(255,255,255,.75);
            border: 1px solid #e5eaf3;
            border-radius: 14px;
            padding: .35rem;
            width: fit-content;
        }
        [data-testid="stTabs"] [role="tab"] {
            border-radius: 10px;
            color: var(--muted);
            padding: .65rem 1rem;
        }
        [data-testid="stTabs"] [aria-selected="true"] {
            background: var(--accent);
            color: white;
        }
        [data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stExpander"] {
            background: var(--surface);
            border: 1px solid #e5eaf3;
            border-radius: 16px;
            box-shadow: 0 8px 28px rgba(35,48,82,.07);
        }
        [data-testid="stForm"] {
            padding: 1.25rem;
        }
        [data-testid="stExpander"] {
            margin-bottom: .65rem;
        }
        [data-testid="stExpander"] summary {
            font-weight: 700;
        }
        .stTextInput input, .stTextArea textarea, [data-testid="stSelectbox"] > div {
            border-radius: 10px !important;
        }
        .stButton button, .stFormSubmitButton button {
            border: 0;
            border-radius: 10px;
            background: var(--accent);
            color: white;
            font-weight: 700;
            box-shadow: 0 6px 16px rgba(91,124,250,.22);
        }
        .stButton button:hover, .stFormSubmitButton button:hover {
            background: var(--accent-dark);
            color: white;
        }
        [data-testid="stChatInput"] {
            border-radius: 14px;
            border: 1px solid #dbe3f0;
            background: white;
            box-shadow: 0 8px 28px rgba(35,48,82,.08);
        }
        [data-testid="stChatMessage"] {
            border-radius: 14px;
        }
        .hero {
            position: relative;
            display: grid;
            grid-template-columns: minmax(0, 1fr) minmax(260px, .82fr);
            align-items: center;
            min-height: 390px;
            overflow: hidden;
            background:
                radial-gradient(ellipse at 75% 52%, rgba(69,139,186,.2), transparent 35%),
                radial-gradient(ellipse at 92% 10%, rgba(184,197,225,.09), transparent 38%),
                linear-gradient(115deg, #10141d 0%, #182332 58%, #1b2c3b 100%);
            border: 1px solid rgba(218,231,247,.16);
            border-radius: 24px;
            padding: 2.25rem 3rem;
            margin-bottom: 1.35rem;
            color: white;
            box-shadow: 0 24px 60px rgba(16,26,43,.18);
        }
        .hero-copy {
            position: relative;
            z-index: 2;
            max-width: 560px;
        }
        .hero-kicker {
            display: inline-flex;
            align-items: center;
            gap: .45rem;
            padding: .4rem .76rem;
            border: 1px solid rgba(210,225,245,.22);
            border-radius: 999px;
            background: rgba(255,255,255,.055);
            color: #c5d3e2;
            font-size: .73rem;
            font-weight: 700;
            letter-spacing: .16em;
        }
        .hero h1 {
            color: white;
            margin: 1.15rem 0 .6rem;
            font-size: clamp(2rem, 4vw, 3.2rem);
            line-height: 1.08;
            letter-spacing: -.045em;
        }
        .hero p {
            max-width: 470px;
            color: rgba(226,234,244,.76);
            margin: .65rem 0 0;
            font-size: 1rem;
            line-height: 1.7;
        }
        .hero-model-wrap {
            position: relative;
            display: grid;
            min-height: 330px;
            place-items: center;
            perspective: 1100px;
        }
        .hero-model-wrap::before {
            position: absolute;
            width: 280px;
            height: 280px;
            border: 1px solid rgba(199,216,240,.12);
            border-radius: 50%;
            background: radial-gradient(circle, rgba(125,170,212,.1), transparent 68%);
            content: "";
            box-shadow: 0 0 70px rgba(94,149,201,.09), inset 0 0 45px rgba(94,149,201,.08);
        }
        .hero-model-wrap::after {
            position: absolute;
            bottom: 20px;
            width: 175px;
            height: 20px;
            border-radius: 50%;
            background: rgba(0,0,0,.52);
            content: "";
            filter: blur(13px);
            transform: rotate(-8deg);
        }
        .phone-model {
            position: relative;
            z-index: 1;
            width: 156px;
            height: 292px;
            box-sizing: border-box;
            border: 1px solid #d5d9df;
            border-radius: 35px;
            background:
                linear-gradient(112deg, #626a73 0%, #e1e4e6 12%, #6f7780 23%, #b8bec5 50%, #555e68 78%, #d2d7dc 100%);
            box-shadow:
                7px 3px 0 -1px #555d67,
                11px 6px 0 -2px #aab0b8,
                24px 28px 42px rgba(0,0,0,.48),
                inset 1px 0 2px rgba(255,255,255,.95);
            transform-style: preserve-3d;
            animation: phone-rotation 18s linear infinite;
            will-change: transform;
        }
        .hero-model-wrap:hover .phone-model {
            animation-play-state: paused;
        }
        .phone-screen, .phone-back {
            position: absolute;
            inset: 6px;
            overflow: hidden;
            border: 1px solid rgba(255,255,255,.32);
            border-radius: 29px;
            backface-visibility: hidden;
            -webkit-backface-visibility: hidden;
            transform-style: preserve-3d;
        }
        .phone-screen {
            display: flex;
            flex-direction: column;
            align-items: stretch;
            padding: 36px 12px 13px;
            background:
                radial-gradient(ellipse at 70% 42%, rgba(98,174,211,.55), transparent 26%),
                radial-gradient(ellipse at 23% 64%, rgba(79,110,175,.72), transparent 40%),
                linear-gradient(156deg, #16283a, #0d1724 76%);
            box-shadow: inset 0 0 0 1px rgba(255,255,255,.09), inset 0 0 28px rgba(5,12,22,.55);
            transform: translateZ(8px);
        }
        .phone-back {
            background:
                radial-gradient(ellipse at 20% 5%, rgba(255,255,255,.34), transparent 38%),
                linear-gradient(132deg, #b9c0c8 0%, #737d89 22%, #aeb5bd 48%, #68727d 76%, #aab2bb 100%);
            box-shadow: inset 0 0 0 1px rgba(255,255,255,.2);
            transform: rotateY(180deg) translateZ(8px);
        }
        .phone-camera-island {
            position: absolute;
            top: 13px;
            left: 12px;
            display: grid;
            width: 68px;
            height: 84px;
            grid-template-columns: repeat(2, 1fr);
            grid-template-rows: repeat(2, 1fr);
            gap: 5px;
            padding: 7px;
            border: 1px solid rgba(255,255,255,.24);
            border-radius: 21px;
            background: linear-gradient(145deg, #505b67, #252e39);
            box-shadow: 0 3px 7px rgba(13,20,28,.32), inset 0 1px 1px rgba(255,255,255,.2);
        }
        .phone-lens {
            width: 25px;
            height: 25px;
            border: 2px solid #9faab5;
            border-radius: 50%;
            background: radial-gradient(circle at 35% 33%, #6b879b 0 8%, #14212d 24%, #04080d 70%);
            box-shadow: inset 0 0 0 2px #1d2731, 0 1px 2px rgba(0,0,0,.45);
        }
        .phone-flash {
            width: 8px;
            height: 8px;
            align-self: center;
            justify-self: center;
            border-radius: 50%;
            background: #e5dfc9;
            box-shadow: 0 0 5px rgba(255,244,206,.45);
        }
        .phone-brand {
            position: absolute;
            top: 49%;
            left: 50%;
            display: grid;
            width: 32px;
            height: 32px;
            place-items: center;
            border: 1px solid rgba(255,255,255,.35);
            border-radius: 50%;
            color: rgba(248,250,252,.86);
            font-size: .75rem;
            font-weight: 600;
            letter-spacing: .04em;
            transform: translate(-50%, -50%);
        }
        .phone-back-label {
            position: absolute;
            right: 0;
            bottom: 17px;
            left: 0;
            color: rgba(25,34,44,.68);
            font-size: .43rem;
            font-weight: 700;
            letter-spacing: .16em;
            text-align: center;
        }
        .phone-side {
            position: absolute;
            border: 1px solid #aeb6bf;
            background: linear-gradient(90deg, #555f69, #d5d9de 48%, #727b86);
            backface-visibility: hidden;
        }
        .phone-side-left, .phone-side-right {
            top: 8px;
            left: 50%;
            width: 16px;
            height: 274px;
            margin-left: -8px;
            border-radius: 6px;
        }
        .phone-side-left { transform: rotateY(-90deg) translateZ(78px); }
        .phone-side-right { transform: rotateY(90deg) translateZ(78px); }
        .phone-side-top, .phone-side-bottom {
            top: 50%;
            left: 8px;
            width: 138px;
            height: 16px;
            margin-top: -8px;
            border-radius: 6px;
            background: linear-gradient(180deg, #626b75, #cdd2d8 50%, #717a85);
        }
        .phone-side-top { transform: rotateX(90deg) translateZ(146px); }
        .phone-side-bottom { transform: rotateX(-90deg) translateZ(146px); }
        .phone-side-right::after {
            position: absolute;
            top: 72px;
            right: 4px;
            width: 3px;
            height: 43px;
            border-radius: 3px;
            background: #363e47;
            box-shadow: 0 49px 0 #363e47;
            content: "";
        }
        .phone-notch {
            position: absolute;
            z-index: 2;
            top: 9px;
            left: 50%;
            width: 62px;
            height: 17px;
            border: 1px solid rgba(255,255,255,.07);
            border-radius: 12px;
            background: #080b10;
            transform: translateX(-50%);
        }
        .phone-notch::after {
            position: absolute;
            top: 5px;
            right: 7px;
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: radial-gradient(circle at 35% 35%, #52667b, #101722 70%);
            content: "";
        }
        .phone-time {
            align-self: flex-start;
            color: white;
            font-size: 1.7rem;
            font-weight: 600;
            line-height: 1;
            letter-spacing: -.04em;
            text-shadow: 0 2px 12px rgba(0,0,0,.25);
        }
        .phone-date {
            align-self: flex-start;
            margin-top: 7px;
            color: rgba(236,243,250,.72);
            font-size: .53rem;
            letter-spacing: .03em;
        }
        .phone-wallpaper {
            position: relative;
            display: grid;
            flex: 1;
            place-items: center;
        }
        .phone-wallpaper::before, .phone-wallpaper::after {
            position: absolute;
            width: 113px;
            height: 113px;
            border: 1px solid rgba(218,239,250,.4);
            border-radius: 50%;
            background: linear-gradient(145deg, rgba(238,246,255,.28), rgba(71,128,172,.08) 42%, rgba(7,19,34,.64));
            content: "";
            box-shadow: inset -10px -8px 20px rgba(0,0,0,.22), 0 0 35px rgba(119,197,230,.16);
        }
        .phone-wallpaper::after {
            width: 146px;
            height: 146px;
            border-color: rgba(204,231,246,.13);
            background: transparent;
            box-shadow: none;
        }
        .phone-apps {
            display: flex;
            width: 100%;
            justify-content: space-around;
            padding: 7px 5px;
            border: 1px solid rgba(255,255,255,.14);
            border-radius: 15px;
            background: rgba(255,255,255,.1);
            backdrop-filter: blur(8px);
        }
        .phone-app-icon {
            display: grid;
            width: 21px;
            height: 21px;
            place-items: center;
            border: 1px solid rgba(255,255,255,.17);
            border-radius: 7px;
            color: white;
            font-size: .62rem;
            font-weight: 700;
            box-shadow: inset 0 1px 2px rgba(255,255,255,.25);
        }
        .phone-app-phone { background: linear-gradient(145deg, #71caa4, #319a78); }
        .phone-app-camera { background: linear-gradient(145deg, #d6dae0, #797f8b); }
        .phone-app-maps { background: linear-gradient(145deg, #71b5e5, #5276ba); }
        .phone-app-mail { background: linear-gradient(145deg, #78b9ee, #417cc5); }
        @keyframes phone-rotation {
            from { transform: rotateX(5deg) rotateY(0deg) rotateZ(-5deg); }
            to { transform: rotateX(5deg) rotateY(360deg) rotateZ(-5deg); }
        }
        @media (prefers-reduced-motion: reduce) {
            .phone-model {
                animation: none;
                transform: rotateX(5deg) rotateY(-18deg) rotateZ(-5deg);
            }
        }
        @media (max-width: 700px) {
            .block-container {
                padding: 1rem .75rem 2rem;
            }
            [data-testid="stTabs"] [role="tablist"] {
                width: 100%;
            }
            [data-testid="stTabs"] [role="tab"] {
                flex: 1;
                padding: .55rem .3rem;
                font-size: .85rem;
            }
            .hero {
                grid-template-columns: 1fr;
                gap: .4rem;
                padding: 1.6rem 1.25rem .2rem;
                text-align: center;
            }
            .hero-copy {
                margin: 0 auto;
            }
            .hero p {
                margin-right: auto;
                margin-left: auto;
                font-size: .95rem;
            }
            .hero-model-wrap {
                min-height: 280px;
            }
            .phone-model {
                transform: scale(.9);
            }
            .hero-model-wrap:hover .phone-model {
                transform: scale(.9);
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_troubleshooting() -> None:
    st.subheader("Troubleshooting guide")
    st.write("Describe the symptoms and recent changes to get a structured, safety-first troubleshooting plan.")
    with st.form("troubleshooting_form"):
        device = st.text_input("Phone make and model", placeholder="For example: phone model, if known")
        operating_system = st.selectbox("Platform", ["Android", "iPhone (iOS)", "Other / not sure"])
        issue = st.selectbox(
            "Main issue",
            ["Battery or charging", "Won't turn on", "Screen or touch", "Wi-Fi or mobile network", "Slow, freezing, or restarting", "Camera or audio", "Storage or apps", "Other"],
        )
        symptoms = st.text_area("What happens? Include any error message", max_chars=1500)
        recent_changes = st.text_area("Anything that changed shortly before this started? (optional)", max_chars=800)
        submitted = st.form_submit_button("Get troubleshooting steps", type="primary")

    if submitted:
        if not symptoms.strip():
            st.warning("Describe at least one symptom so the assistant can give relevant steps.")
        else:
            prompt = (
                "Create a safe troubleshooting plan. Start with low-risk checks, order steps from easiest to more involved, "
                "explain what each result means, and state when to stop and get professional help. Do not recommend a factory reset "
                "unless all safe alternatives and a verified backup are discussed.\n\n"
                f"Device: {device.strip() or 'Not provided'}\nPlatform: {operating_system}\nIssue: {issue}\n"
                f"Symptoms: {symptoms.strip()}\nRecent changes: {recent_changes.strip() or 'None provided'}"
            )
            try:
                st.session_state.troubleshooting_result = get_ai_response([{"role": "user", "content": prompt}])
                st.session_state.troubleshooting_error = ""
            except (MissingAPIKeyError, RuntimeError) as exc:
                st.session_state.troubleshooting_error = str(exc)
                st.session_state.troubleshooting_result = ""

    if st.session_state.get("troubleshooting_error"):
        st.error(st.session_state.troubleshooting_error)
    if st.session_state.get("troubleshooting_result"):
        st.markdown("#### Suggested steps")
        st.markdown(st.session_state.troubleshooting_result)
    st.caption("For smoke, a swollen battery, unusual heat, liquid inside the device, or electrical damage, stop using it and contact a qualified repair professional.")


def render_maintenance() -> None:
    st.subheader("Maintenance library")
    st.write("Browse practical care guidance by topic or search for a particular concern.")
    categories = ["All topics", *dict.fromkeys(tip["category"] for tip in MAINTENANCE_TIPS)]
    selected_category = st.selectbox("Filter by topic", categories)
    search = st.text_input("Search maintenance tips", placeholder="Try: battery, backup, permissions")
    query = search.casefold().strip()
    matches = [
        tip for tip in MAINTENANCE_TIPS
        if (selected_category == "All topics" or tip["category"] == selected_category)
        and (not query or query in tip["title"].casefold() or query in tip["detail"].casefold() or query in tip["category"].casefold())
    ]
    if not matches:
        st.info("No tips match that search. Try a broader term or choose All topics.")
    for tip in matches:
        with st.expander(f"{tip['title']}  ·  {tip['category']}"):
            st.write(tip["detail"])


def render_study_buddy() -> None:
    st.subheader("Technology Study Buddy")
    st.write("Ask about phone hardware, operating systems, wireless technology, repair concepts, or study topics. Request an explanation, worked example, flashcards, or a quiz.")
    if st.button("Clear study conversation", key="clear_study_chat"):
        st.session_state.study_messages = []
        st.rerun()

    for message in st.session_state.study_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask a question or request a quiz")
    if prompt:
        st.session_state.study_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Preparing an explanation..."):
                try:
                    response = get_ai_response(st.session_state.study_messages[-12:])
                    st.markdown(response)
                    st.session_state.study_messages.append({"role": "assistant", "content": response})
                except (MissingAPIKeyError, RuntimeError) as exc:
                    show_ai_error(exc)


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, page_icon="📱", layout="wide")
    apply_modern_theme()
    st.markdown(
        """
        <div class="hero">
            <div class="hero-copy">
                <span class="hero-kicker">DEVICE CARE&nbsp; · &nbsp;TROUBLESHOOTING&nbsp; · &nbsp;LEARNING</span>
                <h1>Mobile Phone<br>Technology</h1>
                <p>Expert maintenance guidance, structured troubleshooting, and an AI-powered learning companion.</p>
            </div>
            <div class="hero-model-wrap" role="img" aria-label="Continuously rotating 360-degree 3D smartphone model">
                <div class="phone-model">
                    <div class="phone-side phone-side-left"></div>
                    <div class="phone-side phone-side-right"></div>
                    <div class="phone-side phone-side-top"></div>
                    <div class="phone-side phone-side-bottom"></div>
                    <div class="phone-back">
                        <div class="phone-camera-island">
                            <span class="phone-lens"></span>
                            <span class="phone-lens"></span>
                            <span class="phone-lens"></span>
                            <span class="phone-flash"></span>
                        </div>
                        <div class="phone-brand">M</div>
                        <div class="phone-back-label">MOBILE TECHNOLOGY</div>
                    </div>
                    <div class="phone-screen">
                        <div class="phone-notch"></div>
                        <div class="phone-time">9:41</div>
                        <div class="phone-date">MONDAY, 20 DECEMBER</div>
                        <div class="phone-wallpaper"></div>
                        <div class="phone-apps">
                            <span class="phone-app-icon phone-app-phone">⌕</span>
                            <span class="phone-app-icon phone-app-camera">◉</span>
                            <span class="phone-app-icon phone-app-maps">◇</span>
                            <span class="phone-app-icon phone-app-mail">✉</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "study_messages" not in st.session_state:
        st.session_state.study_messages = []
    if "troubleshooting_result" not in st.session_state:
        st.session_state.troubleshooting_result = ""
    if "troubleshooting_error" not in st.session_state:
        st.session_state.troubleshooting_error = ""

    with st.sidebar:
        st.header("About this app")
        st.write("Use the maintenance library for immediate offline guidance. The troubleshooting assistant and study buddy send your prompt to Groq when GROQ_API_KEY is configured.")
        st.caption(f"Configured model: {os.getenv('GROQ_MODEL', DEFAULT_MODEL).strip() or DEFAULT_MODEL}")
        st.warning("Do not enter passwords, personal identifiers, or other sensitive information into AI prompts.")

    maintenance_tab, troubleshooting_tab, study_tab = st.tabs(["Maintenance", "Troubleshooting", "Study Buddy"])
    with maintenance_tab:
        render_maintenance()
    with troubleshooting_tab:
        render_troubleshooting()
    with study_tab:
        render_study_buddy()


if __name__ == "__main__":
    main()
