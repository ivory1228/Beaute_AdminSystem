# admin.py
import customtkinter as ctk
import sqlite3
from tkinter import messagebox
from datetime import datetime, date
import re
from database import get_all_appointments, add_appointment, update_appointment_status, delete_appointment, get_today_stats, mark_dp_forfeited, update_remaining_balance

# --- COLOR PALETTE - MODERN AESTHETIC ---
PRIMARY = "#5D101D"           # Dark Maroon
SECONDARY = "#F9EAEA"         # Soft Light Pink
ACCENT = "#E19191"            # Dusty Rose
SUCCESS = "#00B669"           # Modern Green
DANGER = "#FF4B6E"            # Rose Red
WARNING = "#FFB84D"           # Soft Orange
BG_COLOR = "#FFF9F9"          # Off-white
CARD_BG = "#FFFFFF"           # Pure White
BORDER_COLOR = "#E2D7D9"      # Light Border
TEXT_DARK = "#222222"         # Dark Text
TEXT_LIGHT = "#888888"        # Light Text

# COMPREHENSIVE SERVICE DATA
SERVICES_DATA = {
    "🫶 EYELASH EXT": [
        "Natural look (₱499)", "Luxury classic (₱599)", "Korean YY (₱599)", 
        "Mascara look (₱699)", "Wispy classic (₱699)", "Volume cat eye (₱799)", 
        "Volume open eye (₱799)", "Volume doll eye (₱799)", "Mega volume (₱999)"
    ],
    "✨ KERATIN LASH & BROW": [
        "Keratin lash lift (₱499)", "Lash lift w/ tint (₱530)", 
        "Brow lamination (₱499)", "Brow threading (₱150)"
    ],
    "💅 NAIL SERVICE": [
        "Nail Gel (₱350)", "Soft Gel (₱480)", "BIAB Gel (₱500)", 
        "Manicure (₱150)", "Pedicure (₱150)", "Nail Art Add-on (₱300)"
    ]
}

def parse_price(price_str):
    """Extract numeric value from price string."""
    try:
        return float(price_str.replace("₱", "").replace(",", "").strip())
    except ValueError:
        return 0.0

def format_price(value):
    """Format number as price."""
    try:
        return f"₱ {float(value):,.2f}"
    except ValueError:
        return "₱ 0.00"

def extract_price_num(service_str):
    """Extract numeric price value from a service string like 'Luxury classic (₱599)'."""
    try:
        m = re.search(r'₱\s*([0-9,]+(?:\.[0-9]+)?)', service_str)
        if m:
            return float(m.group(1).replace(',', ''))
    except Exception:
        pass
    return 0.0

def calculate_remaining_balance(total_price, down_payment, dp_status):
    """Calculate remaining balance based on payment status.
    
    Formula:
    - If DP Payment Status is "Paid": Remaining = Total Price - Down Payment
    - If DP Payment Status is "Unpaid": Remaining = Total Price
    """
    try:
        total = parse_price(total_price)
        dp = parse_price(down_payment)
        
        if dp_status == "Paid":
            remaining = total - dp
        else:
            remaining = total
        
        # Ensure remaining balance is never negative
        remaining = max(0.0, remaining)
        return remaining
    except Exception:
        return 0.0

def determine_payment_status(remaining_balance):
    """Determine if total payment is complete.
    
    - If Remaining Balance = 0: Status is "Paid"
    - If Remaining Balance > 0: Status is "Unpaid"
    """
    try:
        balance = parse_price(remaining_balance) if isinstance(remaining_balance, str) else remaining_balance
        return "Paid" if balance == 0 else "Unpaid"
    except Exception:
        return "Unpaid"


def show_admin(main_app=None):
    """Main admin dashboard window."""
    adm = ctk.CTkToplevel() 
    adm.title("BEAUTÉ SHOP | Admin Dashboard")
    adm.geometry("1600x950")
    adm.configure(fg_color=BG_COLOR)
    
    # Store selected services
    selected_services = []
    
    # --- CORE FUNCTIONALITIES ---
    def add_service(service):
        """Add service to selected list."""
        if service not in selected_services:
            selected_services.append(service)
            update_service_tags()
            calculate_total()

    def remove_service(service):
        """Remove service from selected list."""
        if service in selected_services:
            selected_services.remove(service)
            update_service_tags()
            calculate_total()

    def reset_services():
        """Clear all selected services."""
        selected_services.clear()
        update_service_tags()
        calculate_total()

    def update_service_tags():
        """Update the service chips display."""
        # Clear existing chips
        for widget in tag_frame.winfo_children(): 
            widget.destroy()
        
        # Display each service as a removable chip
        for service in selected_services:
            tag = ctk.CTkFrame(tag_frame, fg_color=SECONDARY, corner_radius=8, height=32)
            tag.pack(side="left", padx=4, pady=2)
            
            lbl = ctk.CTkLabel(tag, text=service, font=("Arial", 10, "bold"), text_color=PRIMARY)
            lbl.pack(side="left", padx=(8, 4), pady=2)
            
            btn = ctk.CTkButton(
                tag, text="✕", width=20, height=20, 
                fg_color="transparent", text_color=PRIMARY, 
                hover_color="#F5C6CB", font=("Arial", 10, "bold"),
                command=lambda s=service: remove_service(s)
            )
            btn.pack(side="left", padx=(0, 4), pady=2)

    def calculate_total():
        """Calculate total price from selected services and auto-set downpayment."""
        total = sum(extract_price_num(s) for s in selected_services)
        price_ent.delete(0, 'end')
        price_ent.insert(0, format_price(total))

        # Auto set downpayment to ₱200.00 when services are selected (or reset when none)
        dp_ent.delete(0, 'end')
        dp_ent.insert(0, format_price(200))
        
        # Update remaining balance
        update_remaining_balance_display()

    def update_remaining_balance_display():
        """Update remaining balance based on Total Price, Down Payment, and DP Status."""
        try:
            total_price = price_ent.get()
            down_payment = dp_ent.get()
            dp_paid = dp_status.get()
            
            print(f"DEBUG: Updating balance - Total: {total_price}, DP: {down_payment}, DP Status: {dp_paid}")
            
            # Calculate remaining balance
            remaining = calculate_remaining_balance(total_price, down_payment, dp_paid)
            print(f"DEBUG: Calculated remaining: {remaining}")
            
            # Enable the field temporarily to update it
            remaining_balance_ent.configure(state="normal")
            remaining_balance_ent.delete(0, 'end')
            remaining_balance_ent.insert(0, format_price(remaining))
            remaining_balance_ent.configure(state="disabled")
            
            print(f"DEBUG: Remaining balance field updated to: {format_price(remaining)}")
            
            # Auto-update Total Payment Status based on remaining balance
            if remaining == 0:
                price_status.set("Paid")
            else:
                price_status.set("Unpaid")
        except Exception as e:
            print(f"Error updating remaining balance: {e}")
            import traceback
            traceback.print_exc()
            remaining_balance_ent.configure(state="normal")
            remaining_balance_ent.delete(0, 'end')
            remaining_balance_ent.insert(0, "₱ 0.00")
            remaining_balance_ent.configure(state="disabled")

    def validate_form():
        """Validate form inputs."""
        errors = []
        
        if not name_ent.get().strip():
            errors.append("Customer name is required")
        
        if not contact_ent.get().strip():
            errors.append("Contact number is required")
        
        if not selected_services:
            errors.append("At least one service must be selected")
        
        if not mon_hv.get() or not day_hv.get() or not year_hv.get():
            errors.append("Appointment date is required")
        
        if not sh_hv.get() or not sm_hv.get() or not sp_hv.get():
            errors.append("Start time is required")
        
        if not eh_hv.get() or not em_hv.get() or not ep_hv.get():
            errors.append("End time is required")
        
        return errors

    def save_booking():
        """Save appointment to database."""
        errors = validate_form()
        if errors:
            messagebox.showerror("Validation Error", "\n".join(f"• {e}" for e in errors))
            return
        
        try:
            full_date = f"{mon_hv.get()} {day_hv.get()}, {year_hv.get()}"
            full_time = f"{sh_hv.get()}:{sm_hv.get()} {sp_hv.get()} - {eh_hv.get()}:{em_hv.get()} {ep_hv.get()}"
            services_str = " + ".join(selected_services)
            
            # Get remaining balance before saving
            remaining_balance = remaining_balance_ent.get()
            
            success = add_appointment(
                name_ent.get().upper(),
                contact_ent.get(),
                full_date,
                full_time,
                services_str,
                price_ent.get(),
                price_status.get(),
                dp_ent.get(),
                dp_status.get(),
                remaining_balance,
                notes_ent.get("1.0", "end-1c") if hasattr(notes_ent, 'get') else ""
            )
            
            if success:
                clear_form()
                refresh_dashboard()
                messagebox.showinfo("Success", "✅ Booking saved successfully!")
            else:
                messagebox.showerror("Error", "Failed to save booking. Please try again.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error saving booking:\n{str(e)}")

    def clear_form():
        """Clear all form inputs."""
        name_ent.delete(0, 'end')
        contact_ent.delete(0, 'end')
        selected_services.clear()
        update_service_tags()
        price_ent.delete(0, 'end')
        price_ent.insert(0, "₱ 0.00")
        dp_ent.delete(0, 'end')
        dp_ent.insert(0, "₱ 200.00")
        remaining_balance_ent.configure(state="normal")
        remaining_balance_ent.delete(0, 'end')
        remaining_balance_ent.insert(0, "₱ 0.00")
        remaining_balance_ent.configure(state="disabled")
        price_status.set("Unpaid")
        dp_status.set("Unpaid")
        
        today = date.today()
        mon_hv.set(today.strftime("%B"))
        day_hv.set(str(today.day).zfill(2))
        year_hv.set(str(today.year))

    def refresh_dashboard():
        """Refresh the active schedule and history display."""
        try:
            for widget in active_scroll.winfo_children():
                widget.destroy()
            for widget in history_scroll.winfo_children():
                widget.destroy()

            rows = get_all_appointments()
            active_rows = []
            history_rows = []

            for row in rows:
                if len(row) > 12 and row[12] != "Scheduled":
                    history_rows.append(row)
                else:
                    active_rows.append(row)

            if not active_rows:
                empty_label = ctk.CTkLabel(
                    active_scroll,
                    text="📭 No active appointments yet. Create your first booking!",
                    font=("Arial", 14, "bold"),
                    text_color=TEXT_LIGHT
                )
                empty_label.pack(pady=50)
            else:
                grouped_data = {}
                for row in active_rows:
                    date_key = row[3]
                    if date_key not in grouped_data:
                        grouped_data[date_key] = []
                    grouped_data[date_key].append(row)

                for date_key in sorted(grouped_data.keys(), key=lambda x: datetime.strptime(x.split(',')[0], '%B %d') if ',' in x else datetime.min):
                    lbl_group = ctk.CTkLabel(
                        active_scroll,
                        text=f"📅 {date_key.upper()}",
                        font=("Arial", 13, "bold"),
                        text_color=PRIMARY
                    )
                    lbl_group.pack(anchor="w", pady=(15, 8), padx=15)

                    for appt in grouped_data[date_key]:
                        display_appointment_card(appt)

            if not history_rows:
                empty_history = ctk.CTkLabel(
                    history_scroll,
                    text="🕘 No history yet. Completed and cancelled appointments will appear here.",
                    font=("Arial", 14, "bold"),
                    text_color=TEXT_LIGHT
                )
                empty_history.pack(pady=50)
            else:
                grouped_history = {}
                for row in history_rows:
                    date_key = row[3]
                    if date_key not in grouped_history:
                        grouped_history[date_key] = []
                    grouped_history[date_key].append(row)

                for date_key in sorted(grouped_history.keys(), key=lambda x: datetime.strptime(x.split(',')[0], '%B %d') if ',' in x else datetime.min):
                    lbl_group = ctk.CTkLabel(
                        history_scroll,
                        text=f"📅 {date_key.upper()}",
                        font=("Arial", 13, "bold"),
                        text_color=PRIMARY
                    )
                    lbl_group.pack(anchor="w", pady=(15, 8), padx=15)

                    for appt in grouped_history[date_key]:
                        display_history_card(appt)

            update_stats()

        except Exception as e:
            print(f"Error refreshing dashboard: {e}")
            error_label = ctk.CTkLabel(
                active_scroll,
                text=f"❌ Error loading appointments",
                font=("Arial", 12),
                text_color=DANGER
            )
            error_label.pack(pady=20)
            error_label = ctk.CTkLabel(
                history_scroll,
                text=f"❌ Error loading history",
                font=("Arial", 12),
                text_color=DANGER
            )
            error_label.pack(pady=20)

    def display_appointment_card(appt):
        """Display a single appointment card."""
        card = ctk.CTkFrame(
            active_scroll,
            fg_color=CARD_BG, 
            corner_radius=12, 
            border_width=2,
            border_color=BORDER_COLOR
        )
        card.pack(fill="x", pady=6, padx=12)
        
        # Left section - appointment info
        left_section = ctk.CTkFrame(card, fg_color="transparent")
        left_section.pack(side="left", padx=15, pady=12, fill="both", expand=True)
        
        # Time
        ctk.CTkLabel(
            left_section, 
            text=f"🕐 {appt[4]}", 
            font=("Arial", 11, "bold"), 
            text_color=ACCENT
        ).pack(anchor="w")

        # Ensure remaining balance is correct based on stored price/dp values
        try:
            total_price = appt[6]
            dp_amt = appt[8]
            dp_stat = appt[9]
            calc_remaining = format_price(calculate_remaining_balance(total_price, dp_amt, dp_stat))
            stored_remaining = appt[10] if len(appt) > 10 else "₱ 0.00"
            if stored_remaining != calc_remaining:
                # Persist corrected remaining balance and set payment status accordingly
                update_remaining_balance(appt[0], calc_remaining, determine_payment_status(calc_remaining))
                remaining_balance = calc_remaining
            else:
                remaining_balance = stored_remaining
        except Exception:
            remaining_balance = appt[10] if len(appt) > 10 else "₱ 0.00"
        
        # Customer name
        ctk.CTkLabel(
            left_section, 
            text=appt[1], 
            font=("Segoe UI", 15, "bold"), 
            text_color=PRIMARY
        ).pack(anchor="w")
        
        # Services
        ctk.CTkLabel(
            left_section, 
            text=f"✨ {appt[5]}", 
            font=("Arial", 11), 
            text_color=TEXT_DARK
        ).pack(anchor="w")
        
        # Contact
        if appt[2]:
            ctk.CTkLabel(
                left_section, 
                text=f"📞 {appt[2]}", 
                font=("Arial", 10), 
                text_color=TEXT_LIGHT
            ).pack(anchor="w")
        
        # Payment info
        price_text = f"Total: {appt[6]} ({appt[7]}) | DP: {appt[8]} ({appt[9]})"
        ctk.CTkLabel(
            left_section, 
            text=price_text, 
            font=("Arial", 10), 
            text_color=TEXT_LIGHT
        ).pack(anchor="w", pady=(4, 0))
        
        # Remaining balance info (index 10)
        remaining_text = f"Remaining: {remaining_balance}"
        ctk.CTkLabel(
            left_section, 
            text=remaining_text, 
            font=("Arial", 10, "bold"), 
            text_color=ACCENT
        ).pack(anchor="w", pady=(2, 0))
        
        # Forfeiture status (index 11)
        dp_forfeited = appt[11] if len(appt) > 11 else "No"
        if dp_forfeited == "Yes":
            ctk.CTkLabel(
                left_section, 
                text="⚠️ DP Forfeited", 
                font=("Arial", 9, "bold"), 
                text_color=DANGER
            ).pack(anchor="w", pady=(2, 0))
        
        # Right section - action buttons
        action_section = ctk.CTkFrame(card, fg_color="transparent")
        action_section.pack(side="right", padx=15, pady=12)
        
        def mark_paid():
            try:
                print(f"DEBUG: Trying to mark appointment {appt[0]} as done")
                result = update_appointment_status(appt[0], "Paid", "Paid", "Done")
                print(f"DEBUG: update_appointment_status returned: {result}")
                if result:
                    result2 = update_remaining_balance(appt[0], "₱ 0.00", "Paid")
                    print(f"DEBUG: update_remaining_balance returned: {result2}")
                    refresh_dashboard()
                else:
                    messagebox.showerror("Error", "Failed to update status")
            except Exception as e:
                print(f"DEBUG: Exception occurred: {e}")
                import traceback
                traceback.print_exc()
                messagebox.showerror("Error", f"Failed to mark done: {e}")
                
        def delete_appt():
            if messagebox.askyesno("Confirm", f"Delete appointment for {appt[1]}?"):
                if delete_appointment(appt[0]):
                    refresh_dashboard()
                else:
                    messagebox.showerror("Error", "Failed to delete appointment")
        
        def cancel_appointment_with_forfeiture():
            """Cancel appointment and mark DP as forfeited."""
            if messagebox.askyesno(
                "Cancel Appointment", 
                f"Cancel appointment for {appt[1]}?\n\n⚠️ Down payment will be marked as FORFEITED."
            ):
                # Mark DP as forfeited
                if mark_dp_forfeited(appt[0]):
                    try:
                        update_appointment_status(appt[0], appt[7], appt[9], "Cancelled")
                        total_price = appt[6]
                        dp_amt = appt[8]
                        dp_stat = appt[9]
                        new_remaining = format_price(calculate_remaining_balance(total_price, dp_amt, dp_stat))
                        update_remaining_balance(appt[0], new_remaining, determine_payment_status(new_remaining))
                    except Exception:
                        pass
                    refresh_dashboard()
                    messagebox.showinfo("Success", "✅ Appointment cancelled. DP marked as forfeited.")
                else:
                    messagebox.showerror("Error", "Failed to cancel appointment")
        
        ctk.CTkButton(
            action_section, 
            text="✓ Mark Paid", 
            width=90, 
            height=32, 
            fg_color=SUCCESS, 
            hover_color="#009858", 
            font=("Arial", 10, "bold"), 
            command=mark_paid
        ).pack(side="left", padx=4)
        
        ctk.CTkButton(
            action_section, 
            text="❌ Cancel", 
            width=80, 
            height=32, 
            fg_color=WARNING, 
            hover_color="#FF9800", 
            text_color="white",
            font=("Arial", 10, "bold"), 
            command=cancel_appointment_with_forfeiture
        ).pack(side="left", padx=4)
        
        ctk.CTkButton(
            action_section, 
            text="🗑 Delete", 
            width=80, 
            height=32, 
            fg_color=DANGER, 
            hover_color="#E63855", 
            text_color="white",
            font=("Arial", 10, "bold"), 
            command=delete_appt
        ).pack(side="left", padx=4)

    def display_history_card(appt):
        """Display a history appointment card."""
        card = ctk.CTkFrame(
            history_scroll,
            fg_color=CARD_BG,
            corner_radius=12,
            border_width=2,
            border_color=BORDER_COLOR
        )
        card.pack(fill="x", pady=6, padx=12)

        left_section = ctk.CTkFrame(card, fg_color="transparent")
        left_section.pack(side="left", padx=15, pady=12, fill="both", expand=True)

        ctk.CTkLabel(
            left_section,
            text=f"🕐 {appt[4]}",
            font=("Arial", 11, "bold"),
            text_color=ACCENT
        ).pack(anchor="w")

        ctk.CTkLabel(
            left_section,
            text=appt[1],
            font=("Segoe UI", 15, "bold"),
            text_color=PRIMARY
        ).pack(anchor="w")

        ctk.CTkLabel(
            left_section,
            text=f"✨ {appt[5]}",
            font=("Arial", 11),
            text_color=TEXT_DARK
        ).pack(anchor="w")

        ctk.CTkLabel(
            left_section,
            text=f"Status: {appt[12] if len(appt) > 12 else 'Done'}",
            font=("Arial", 10, "bold"),
            text_color=PRIMARY
        ).pack(anchor="w", pady=(4, 0))

        ctk.CTkLabel(
            left_section,
            text=f"Total: {appt[6]} ({appt[7]}) | DP: {appt[8]} ({appt[9]})",
            font=("Arial", 10),
            text_color=TEXT_LIGHT
        ).pack(anchor="w", pady=(2, 0))

    def update_stats():
        """Update statistics cards."""
        try:
            today_count, pending_count, revenue = get_today_stats()
            lbl_stat1_val.configure(text=f"{today_count} appointments")
            lbl_stat2_val.configure(text=str(pending_count))
            lbl_stat3_val.configure(text=format_price(revenue) if revenue > 0 else "₱ 0.00")
        except Exception as e:
            print(f"Error updating stats: {e}")

    # --- LEFT PANEL - BOOKING FORM ---
    left_panel = ctk.CTkScrollableFrame(
        adm, 
        width=480, 
        fg_color=CARD_BG, 
        corner_radius=0
    )
    left_panel.pack(side="left", fill="y", padx=0, pady=0)
    
    # Header
    form_header = ctk.CTkFrame(left_panel, fg_color=PRIMARY, corner_radius=0)
    form_header.pack(fill="x", padx=0, pady=0)
    
    ctk.CTkLabel(
        form_header, 
        text="📋 NEW BOOKING FORM", 
        font=("Arial", 16, "bold"), 
        text_color="white"
    ).pack(pady=12)
    
    # Customer Info Section
    section_label = ctk.CTkLabel(left_panel, text="👤 CUSTOMER INFO", font=("Arial", 12, "bold"), text_color=PRIMARY)
    section_label.pack(pady=(15, 8), padx=20, anchor="w")
    
    # Customer Name
    ctk.CTkLabel(left_panel, text="Full Name *", font=("Arial", 11, "bold"), text_color=PRIMARY).pack(anchor="w", pady=(6, 2), padx=20)
    name_ent = ctk.CTkEntry(
        left_panel, 
        placeholder_text="Type customer name...", 
        height=40, 
        border_color=BORDER_COLOR, 
        fg_color="#FAFAFA"
    )
    name_ent.pack(fill="x", pady=(0, 10), padx=20)
    
    # Contact
    ctk.CTkLabel(left_panel, text="Contact Number *", font=("Arial", 11, "bold"), text_color=PRIMARY).pack(anchor="w", pady=(0, 2), padx=20)
    contact_ent = ctk.CTkEntry(
        left_panel, 
        placeholder_text="09XX-XXX-XXXX", 
        height=40, 
        border_color=BORDER_COLOR, 
        fg_color="#FAFAFA"
    )
    contact_ent.pack(fill="x", pady=(0, 15), padx=20)
    
    # Date & Time Section
    section_label = ctk.CTkLabel(left_panel, text="📅 DATE & TIME", font=("Arial", 12, "bold"), text_color=PRIMARY)
    section_label.pack(pady=(10, 8), padx=20, anchor="w")
    
    # Date selectors
    date_row = ctk.CTkFrame(left_panel, fg_color="transparent")
    date_row.pack(fill="x", padx=20, pady=(0, 10))
    
    mon_hv = ctk.CTkComboBox(
        date_row, 
        values=["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
        width=130,
        border_color=BORDER_COLOR,
        height=38
    )
    mon_hv.pack(side="left", padx=(0, 4), fill="x", expand=True)
    
    day_hv = ctk.CTkComboBox(
        date_row, 
        values=[str(i).zfill(2) for i in range(1, 32)], 
        width=90,
        border_color=BORDER_COLOR,
        height=38
    )
    day_hv.pack(side="left", padx=4, fill="x", expand=True)
    
    current_year = date.today().year
    year_hv = ctk.CTkComboBox(
        date_row, 
        values=[str(yr) for yr in range(2020, current_year + 1)], 
        width=110,
        border_color=BORDER_COLOR,
        height=38
    )
    year_hv.pack(side="left", padx=(4, 0), fill="x", expand=True)
    
    # Set default date to today
    today = date.today()
    mon_hv.set(today.strftime("%B"))
    day_hv.set(str(today.day).zfill(2))
    year_hv.set(str(today.year))
    
    # Time selectors
    time_label = ctk.CTkLabel(left_panel, text="Start Time", font=("Arial", 10, "bold"), text_color=TEXT_LIGHT).pack(anchor="w", padx=20, pady=(8, 3))
    start_row = ctk.CTkFrame(left_panel, fg_color="transparent")
    start_row.pack(fill="x", padx=20, pady=(0, 8))
    
    sh_hv = ctk.CTkComboBox(start_row, values=[str(i).zfill(2) for i in range(1, 13)], width=80, border_color=BORDER_COLOR, height=38)
    sm_hv = ctk.CTkComboBox(start_row, values=[str(i).zfill(2) for i in range(0, 60, 5)], width=80, border_color=BORDER_COLOR, height=38)
    sp_hv = ctk.CTkComboBox(start_row, values=["AM", "PM"], width=90, border_color=BORDER_COLOR, height=38)
    
    sh_hv.pack(side="left", padx=2); sm_hv.pack(side="left", padx=2); sp_hv.pack(side="left", padx=2)
    sh_hv.set("09"); sm_hv.set("00"); sp_hv.set("AM")
    
    time_label = ctk.CTkLabel(left_panel, text="End Time", font=("Arial", 10, "bold"), text_color=TEXT_LIGHT).pack(anchor="w", padx=20, pady=(8, 3))
    end_row = ctk.CTkFrame(left_panel, fg_color="transparent")
    end_row.pack(fill="x", padx=20, pady=(0, 12))
    
    eh_hv = ctk.CTkComboBox(end_row, values=[str(i).zfill(2) for i in range(1, 13)], width=80, border_color=BORDER_COLOR, height=38)
    em_hv = ctk.CTkComboBox(end_row, values=[str(i).zfill(2) for i in range(0, 60, 5)], width=80, border_color=BORDER_COLOR, height=38)
    ep_hv = ctk.CTkComboBox(end_row, values=["AM", "PM"], width=90, border_color=BORDER_COLOR, height=38)
    
    eh_hv.pack(side="left", padx=2); em_hv.pack(side="left", padx=2); ep_hv.pack(side="left", padx=2)
    eh_hv.set("11"); em_hv.set("00"); ep_hv.set("AM")
    
    # Services Section
    section_label = ctk.CTkLabel(left_panel, text="💅 SERVICES", font=("Arial", 12, "bold"), text_color=PRIMARY)
    section_label.pack(pady=(10, 8), padx=20, anchor="w")
    
    # Service tabs
    tabs = ctk.CTkTabview(
        left_panel, 
        height=200, 
        width=430,
        segmented_button_selected_color=PRIMARY,
        segmented_button_unselected_hover_color=SECONDARY
    )
    tabs.pack(pady=(0, 12), padx=20, fill="x")
    
    for category, services in SERVICES_DATA.items():
        tabs.add(category)
        tab_scroller = ctk.CTkScrollableFrame(tabs.tab(category), fg_color="#FAFAFA")
        tab_scroller.pack(fill="both", expand=True, padx=0, pady=0)
        
        for service_item in services:
            service_btn = ctk.CTkButton(
                tab_scroller, 
                text=service_item, 
                fg_color="#FFFFFF", 
                text_color=TEXT_DARK, 
                hover_color=SECONDARY,
                anchor="w", 
                height=35, 
                font=("Arial", 11),
                border_width=1, 
                border_color=BORDER_COLOR,
                command=lambda item=service_item: add_service(item)
            )
            service_btn.pack(fill="x", pady=2, padx=2)
    
    # Selected services
    ctk.CTkLabel(left_panel, text="📌 Selected Services", font=("Arial", 11, "bold"), text_color=PRIMARY).pack(anchor="w", padx=20, pady=(10, 4))
    
    chip_header = ctk.CTkFrame(left_panel, fg_color="transparent")
    chip_header.pack(fill="x", padx=20, pady=(0, 6))
    
    ctk.CTkButton(
        chip_header, 
        text="🔄 Reset", 
        width=80, 
        height=28, 
        fg_color="transparent", 
        text_color=PRIMARY, 
        hover_color=SECONDARY, 
        font=("Arial", 9, "bold"), 
        command=reset_services
    ).pack(side="right")
    
    tag_frame = ctk.CTkFrame(left_panel, fg_color="transparent", height=40)
    tag_frame.pack(fill="x", padx=20, pady=(0, 12))
    
    # Payment Section
    section_label = ctk.CTkLabel(left_panel, text="💰 PAYMENT", font=("Arial", 12, "bold"), text_color=PRIMARY)
    section_label.pack(pady=(10, 8), padx=20, anchor="w")
    
    # Total Price
    ctk.CTkLabel(left_panel, text="Total Price", font=("Arial", 10, "bold"), text_color=PRIMARY).pack(anchor="w", padx=20, pady=(0, 2))
    price_ent = ctk.CTkEntry(
        left_panel, 
        height=38, 
        border_color=BORDER_COLOR, 
        fg_color="#FAFAFA"
    )
    price_ent.pack(fill="x", pady=(0, 10), padx=20)
    price_ent.insert(0, "₱ 0.00")
    price_ent.bind("<KeyRelease>", lambda e: update_remaining_balance_display())
    
    # Payment Status (Total)
    ctk.CTkLabel(left_panel, text="Payment Status (Total)", font=("Arial", 10, "bold"), text_color=PRIMARY).pack(anchor="w", padx=20, pady=(0, 2))
    price_status = ctk.CTkOptionMenu(
        left_panel, 
        values=["Unpaid", "Paid"], 
        fg_color=PRIMARY, 
        button_color=PRIMARY, 
        height=38
    )
    price_status.pack(fill="x", pady=(0, 10), padx=20)
    price_status.set("Unpaid")
    
    # Downpayment
    ctk.CTkLabel(left_panel, text="Down Payment", font=("Arial", 10, "bold"), text_color=PRIMARY).pack(anchor="w", padx=20, pady=(0, 2))
    dp_ent = ctk.CTkEntry(
        left_panel, 
        height=38, 
        border_color=BORDER_COLOR, 
        fg_color="#FAFAFA"
    )
    dp_ent.pack(fill="x", pady=(0, 10), padx=20)
    dp_ent.insert(0, "₱ 200.00")
    dp_ent.bind("<KeyRelease>", lambda e: update_remaining_balance_display())
    
    # Payment Status (DP)
    ctk.CTkLabel(left_panel, text="DP Payment Status", font=("Arial", 10, "bold"), text_color=PRIMARY).pack(anchor="w", padx=20, pady=(0, 2))
    dp_status = ctk.CTkOptionMenu(
        left_panel, 
        values=["Unpaid", "Paid"], 
        fg_color=PRIMARY, 
        button_color=PRIMARY, 
        height=38,
        command=lambda _: update_remaining_balance_display()
    )
    dp_status.pack(fill="x", pady=(0, 15), padx=20)
    dp_status.set("Unpaid")
    
    # Remaining Balance (Readonly)
    ctk.CTkLabel(left_panel, text="Remaining Balance", font=("Arial", 10, "bold"), text_color=PRIMARY).pack(anchor="w", padx=20, pady=(0, 2))
    remaining_balance_ent = ctk.CTkEntry(
        left_panel, 
        height=38, 
        border_color=BORDER_COLOR, 
        fg_color="#F0F0F0",
        state="normal"
    )
    remaining_balance_ent.pack(fill="x", pady=(0, 3), padx=20)
    remaining_balance_ent.insert(0, "₱ 0.00")
    remaining_balance_ent.configure(state="disabled")
    
    # Non-refundable down payment note
    note_frame = ctk.CTkFrame(left_panel, fg_color="#FFF3E0", corner_radius=6)
    note_frame.pack(fill="x", padx=20, pady=(0, 15))
    
    ctk.CTkLabel(
        note_frame, 
        text="📌 Down payment is non-refundable once reservation is confirmed.",
        font=("Arial", 9),
        text_color="#E65100",
        wraplength=300
    ).pack(padx=10, pady=8)
    
    # Notes
    ctk.CTkLabel(left_panel, text="📝 Notes (Optional)", font=("Arial", 10, "bold"), text_color=PRIMARY).pack(anchor="w", padx=20, pady=(0, 2))
    notes_ent = ctk.CTkTextbox(left_panel, height=60, border_color=BORDER_COLOR, fg_color="#FAFAFA")
    notes_ent.pack(fill="x", pady=(0, 15), padx=20)
    
    # Action buttons
    btn_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
    btn_frame.pack(fill="x", padx=20, pady=(0, 20))
    
    ctk.CTkButton(
        btn_frame, 
        text="💾 SAVE BOOKING", 
        fg_color=PRIMARY, 
        hover_color="#3D0A13", 
        height=45, 
        font=("Arial", 12, "bold"), 
        command=save_booking
    ).pack(fill="x", pady=(0, 8))
    
    ctk.CTkButton(
        btn_frame, 
        text="🔄 CLEAR FORM", 
        fg_color=SECONDARY, 
        text_color=PRIMARY, 
        hover_color="#F5C6CB", 
        height=40, 
        font=("Arial", 11, "bold"), 
        command=clear_form
    ).pack(fill="x")
    
    # --- RIGHT PANEL - SCHEDULE VIEW ---
    right_panel = ctk.CTkFrame(adm, fg_color="transparent")
    right_panel.pack(side="right", fill="both", expand=True, padx=25, pady=20)
    
    # Title
    title_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
    title_frame.pack(fill="x", pady=(0, 15))
    
    ctk.CTkLabel(
        title_frame, 
        text="📅 SCHEDULE & APPOINTMENTS", 
        font=("Georgia", 22, "bold"), 
        text_color=PRIMARY
    ).pack(anchor="w")
    
    # Stats cards
    stats_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
    stats_frame.pack(fill="x", pady=(0, 15))
    
    # Card 1 - Today's Appointments
    card1 = ctk.CTkFrame(stats_frame, fg_color=CARD_BG, corner_radius=12, border_width=2, border_color="#E8D4D8")
    card1.pack(side="left", padx=(0, 10), expand=True, fill="x")
    
    card1_content = ctk.CTkFrame(card1, fg_color="transparent")
    card1_content.pack(padx=15, pady=12, fill="x")
    
    ctk.CTkLabel(card1_content, text="📅", font=("Arial", 28)).pack(anchor="w")
    ctk.CTkLabel(card1_content, text="Today", font=("Arial", 11, "bold"), text_color=TEXT_LIGHT).pack(anchor="w", pady=(4, 0))
    lbl_stat1_val = ctk.CTkLabel(card1_content, text="0 appointments", font=("Arial", 14, "bold"), text_color=TEXT_DARK)
    lbl_stat1_val.pack(anchor="w")
    
    # Card 2 - Pending
    card2 = ctk.CTkFrame(stats_frame, fg_color=CARD_BG, corner_radius=12, border_width=2, border_color="#FFC6D9")
    card2.pack(side="left", padx=10, expand=True, fill="x")
    
    card2_content = ctk.CTkFrame(card2, fg_color="transparent")
    card2_content.pack(padx=15, pady=12, fill="x")
    
    ctk.CTkLabel(card2_content, text="🕒", font=("Arial", 28)).pack(anchor="w")
    ctk.CTkLabel(card2_content, text="Pending Payments", font=("Arial", 11, "bold"), text_color=TEXT_LIGHT).pack(anchor="w", pady=(4, 0))
    lbl_stat2_val = ctk.CTkLabel(card2_content, text="0", font=("Arial", 14, "bold"), text_color=TEXT_DARK)
    lbl_stat2_val.pack(anchor="w")
    
    # Card 3 - Revenue
    card3 = ctk.CTkFrame(stats_frame, fg_color=CARD_BG, corner_radius=12, border_width=2, border_color="#D4F4DD")
    card3.pack(side="left", padx=(10, 0), expand=True, fill="x")
    
    card3_content = ctk.CTkFrame(card3, fg_color="transparent")
    card3_content.pack(padx=15, pady=12, fill="x")
    
    ctk.CTkLabel(card3_content, text="💰", font=("Arial", 28)).pack(anchor="w")
    ctk.CTkLabel(card3_content, text="Today's Revenue", font=("Arial", 11, "bold"), text_color=TEXT_LIGHT).pack(anchor="w", pady=(4, 0))
    lbl_stat3_val = ctk.CTkLabel(card3_content, text="₱ 0.00", font=("Arial", 14, "bold"), text_color=TEXT_DARK)
    lbl_stat3_val.pack(anchor="w")
    
    # Refresh button
    refresh_btn_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
    refresh_btn_frame.pack(fill="x", pady=(0, 12))
    
    ctk.CTkButton(
        refresh_btn_frame, 
        text="🔄 Refresh", 
        width=120, 
        height=32,
        fg_color=ACCENT,
        hover_color="#D17070",
        font=("Arial", 10, "bold"),
        command=refresh_dashboard
    ).pack(side="right")
    
    # Appointments and history tabs
    calendar_tabs = ctk.CTkTabview(right_panel, width=900)
    calendar_tabs.pack(fill="both", expand=True)
    calendar_tabs.add("Appointments")
    calendar_tabs.add("History")
    calendar_tabs.set("Appointments")

    active_scroll = ctk.CTkScrollableFrame(calendar_tabs.tab("Appointments"), fg_color="transparent")
    active_scroll.pack(fill="both", expand=True)

    history_scroll = ctk.CTkScrollableFrame(calendar_tabs.tab("History"), fg_color="transparent")
    history_scroll.pack(fill="both", expand=True)

    # Load initial data
    refresh_dashboard()
    
    # Close handler
    def handle_window_close():
        if main_app:
            main_app.deiconify()
        adm.destroy()
    
    adm.protocol("WM_DELETE_WINDOW", handle_window_close)