import os

from groq import APIConnectionError, APIStatusError, Groq
import streamlit as st


GROQ_MODEL = "openai/gpt-oss-120b"


def _get_api_key():
    api_key = os.environ.get("GROQ_API_KEY")
    if api_key:
        return api_key

    try:
        return st.secrets.get("GROQ_API_KEY", "")
    except Exception as exc:
        if exc.__class__.__name__ == "StreamlitSecretNotFoundError":
            return ""
        raise


def _top_players(deliveries, season_lookup=None, season=None):
    data = deliveries
    if season is not None:
        if season_lookup is not None:
            data = data[data["match_id"].map(season_lookup) == season]

    top_batters = (
        data.groupby("batsman")["batsman_runs"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
    )
    if "credited_wickets" in data:
        top_bowlers = (
            data.groupby("bowler")["credited_wickets"]
            .sum()
            .sort_values(ascending=False)
            .head(5)
        )
    else:
        wicket_deliveries = data[
            data["dismissal_kind"].notna() & (data["dismissal_kind"] != "run out")
        ]
        top_bowlers = wicket_deliveries.groupby("bowler").size().sort_values(ascending=False).head(5)

    batters = ", ".join(f"{name}: {int(runs)} runs" for name, runs in top_batters.items())
    bowlers = ", ".join(f"{name}: {int(wickets)} wickets" for name, wickets in top_bowlers.items())
    return batters or "not available", bowlers or "not available"


def _build_dataset_context(matches, deliveries):
    first_season = int(matches["season"].min())
    latest_season = int(matches["season"].max())
    seasons = matches.groupby("season").size().sort_index()
    season_counts = ", ".join(f"{int(year)}: {int(count)} matches" for year, count in seasons.items())
    team_wins = matches["winner"].dropna().value_counts().head(8)
    team_summary = ", ".join(f"{team}: {int(wins)} wins" for team, wins in team_wins.items())

    season_lookup = matches.set_index("id")["season"]
    all_time_batters, all_time_bowlers = _top_players(deliveries)
    latest_batters, latest_bowlers = _top_players(deliveries, season_lookup, latest_season)

    return (
        f"Dataset source: Cricsheet IPL ball-by-ball records, licensed under ODC-BY 1.0. "
        f"Coverage: {first_season}–{latest_season}. Total matches: {len(matches)}; "
        f"deliveries: {len(deliveries)}. "
        f"Season match counts: {season_counts}. "
        f"Teams with most recorded wins: {team_summary}. "
        f"Leading run scorers across the selected seasons: {all_time_batters}. "
        f"Leading wicket takers across the selected seasons: {all_time_bowlers}. "
        f"Top run scorers in {latest_season}: {latest_batters}. "
        f"Top wicket takers in {latest_season}: {latest_bowlers}."
    )


def _ask_groq(api_key, messages):
    client = Groq(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
        )
        return response.choices[0].message.content.strip()
    except APIStatusError as exc:
        detail = exc.response.text.strip() or str(exc)
        raise RuntimeError(f"Groq returned HTTP {exc.status_code}. Details: {detail}") from None
    except APIConnectionError:
        raise RuntimeError("Could not connect to Groq. Check your internet connection and try again.") from None


def render(matches, deliveries):
    st.markdown('<h2 class="section-title">🤖 IPL AI Assistant</h2>', unsafe_allow_html=True)
    st.caption(
        "Ask about the dashboard’s IPL stats. Answers use Cricsheet historical data and Groq; "
        "your prompts are sent to Groq."
    )

    api_key = _get_api_key()
    if not api_key:
        st.info(
            "Add your Groq key as `GROQ_API_KEY` in Streamlit secrets or as an environment variable "
            "to enable the assistant."
        )
        return

    history = st.session_state.setdefault("ipl_ai_messages", [])
    if st.button("Clear chat", key="clear_ipl_ai_chat", type="tertiary"):
        st.session_state["ipl_ai_messages"] = []
        st.rerun()

    for message in history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask about IPL teams, seasons, batters, or bowlers")
    if not prompt:
        return

    history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    system_message = {
        "role": "system",
        "content": (
            "You are IPL AI Assistant, a concise guide to this IPL Analytics Dashboard. "
            "Use the supplied dataset summary for dashboard statistics and identify them as "
            "Cricsheet-based. Do not present them as official league-published records. "
            "If a requested exact statistic "
            "is not in the summary, say so instead of inventing it. For general cricket questions, "
            "answer normally and distinguish general facts from dashboard data.\n\n"
            f"Dataset summary: {_build_dataset_context(matches, deliveries)}"
        ),
    }
    request_messages = [system_message, *history[-12:]]

    with st.chat_message("assistant", avatar=":material/smart_toy:"):
        try:
            with st.spinner("Thinking..."):
                answer = _ask_groq(api_key, request_messages)
            st.markdown(answer)
            history.append({"role": "assistant", "content": answer})
        except RuntimeError as exc:
            st.error(str(exc))
