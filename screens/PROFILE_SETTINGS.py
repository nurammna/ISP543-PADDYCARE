import streamlit as st


def render(ctx, user):
    ctx["page_header"](
        "Account & farm",
        "Profile & settings.",
        "Manage your farmer details and farm overview.",
    )

    email = st.session_state.get("email", "")
    records = ctx["diagnosis_history"](email) if email else []
    total_checks = len(records)
    last_record = records[0] if records else None

    current_name = user.get("name", "Farmer")
    current_role = user.get("role", "Farmer")
    current_farm = user.get("farm", "My Paddy Field")
    current_location = user.get("state") or user.get("location") or "Not set"
    current_size = st.session_state.get("farm_size", user.get("farm_size", ""))

    avatars = {
        "Female": "👩🏽‍🌾",
        "Male": "👨🏽‍🌾",
    }
    current_gender = st.session_state.get("profile_avatar", "Female")
    avatar_icon = avatars.get(current_gender, "👩🏽‍🌾")

    left, right = st.columns([1, 2])

    # LEFT COLUMN: Profile Summary & Farm Overview
    with left:
        st.markdown(
            f"""
            <div class="card" style="
                display:flex; flex-direction:column; align-items:center;
                justify-content:center; text-align:center; padding:1.6rem 1.2rem;">
                <div style="
                    width:88px; height:88px; margin-bottom:0.85rem;
                    border-radius:50%; background:#dfecc8;
                    display:grid; place-items:center; font-size:2.6rem;">
                    {avatar_icon}
                </div>
                <div style="font-size:1.35rem; font-weight:700; margin-bottom:0.35rem;">
                    {current_name}
                </div>
                <span class="pill">{current_role}</span>
                <p style="margin:0.65rem 0 0; opacity:0.75; font-size:0.9rem;">
                    {current_farm}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="card" style="margin-top:1rem;">
                <span class="eyebrow">Farm overview</span>
                <p style="margin:0.6rem 0 0.35rem;"><b>Farm:</b> {current_farm}</p>
                <p style="margin:0.35rem 0;"><b>Location:</b> {current_location}</p>
                <p style="margin:0.35rem 0;"><b>Farm size:</b> {current_size or "Not set"}</p>
                <p style="margin:0.35rem 0 0;"><b>Total checks:</b> {total_checks} scan(s)</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("View diagnosis history", use_container_width=True):
            st.session_state.screen = "DIAGNOSIS_HISTORY"
            st.rerun()

    # RIGHT COLUMN: Form + Activity
    with right:
        with st.container(border=True):
            st.subheader("Personal & Farm Details")
            with st.form("profile_form"):
                avatar_choice = st.radio(
                    "Profile picture",
                    options=["Female", "Male"],
                    index=0 if current_gender == "Female" else 1,
                    horizontal=True,
                    format_func=lambda g: f"{avatars[g]} {g}",
                )

                c1, c2 = st.columns(2)
                with c1:
                    new_name = st.text_input("Full name", value=current_name)
                with c2:
                    new_farm = st.text_input("Farm / field name", value=current_farm)

                new_size = st.text_input(
                    "Farm size (optional)",
                    value=current_size,
                    placeholder="e.g. 4.5 Acres",
                )

                if st.form_submit_button("Save changes", type="primary", use_container_width=True):
                    if not new_name.strip() or not new_farm.strip():
                        st.warning("Name and farm/field name cannot be empty.")
                    else:
                        updated_user = ctx["update_user_profile"](
                            email=st.session_state.email,
                            name=new_name.strip(),
                            farm=new_farm.strip(),
                            phone=user.get("phone", ""),
                            language=user.get("language", "English"),
                        )
                        st.session_state.farm_size = new_size.strip()
                        st.session_state.profile_avatar = avatar_choice
                        if updated_user:
                            st.session_state.user = updated_user
                            st.success("Profile updated and saved!")
                            st.rerun()

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.subheader("Recent Field Activity & Insights")
            last_date = last_record["timestamp"].split(",")[0] if last_record else "No checks yet"
            last_disease = last_record["disease"] if last_record else "—"
            last_risk = last_record["risk"] if last_record else "—"

            st.markdown(
                f"""
                <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:0.75rem; margin-bottom:0.75rem;">
                    <div class="card" style="height:100%; display:flex; flex-direction:column; justify-content:center; padding:1rem;">
                        <span class="eyebrow">Total checks</span>
                        <div style="font-size:1.15rem; font-weight:700; margin-top:0.35rem;">{total_checks}</div>
                    </div>
                    <div class="card" style="height:100%; display:flex; flex-direction:column; justify-content:center; padding:1rem;">
                        <span class="eyebrow">Last check</span>
                        <div style="font-size:1.0rem; font-weight:700; margin-top:0.35rem;">{last_date}</div>
                    </div>
                    <div class="card" style="height:100%; display:flex; flex-direction:column; justify-content:center; padding:1rem;">
                        <span class="eyebrow">Latest risk</span>
                        <div style="font-size:1.0rem; font-weight:700; margin-top:0.35rem;">{last_risk} ({last_disease})</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if records:
                for r in records[:3]:
                    st.write(f"• **{r['timestamp']}** — {r['disease']} ({r['risk']} risk)")
            else:
                st.info("Complete a symptom check to see your recent field activity here.")