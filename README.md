# ✨ BEAUTÉ SHOP - Premium Admin System

A modern, fully functional appointment and payment management system for beauty studios specializing in lashes, brows, and nails.

## 🎨 Modern Design Features

### Visual Aesthetics
- **Color Palette**: Premium maroon (#5D101D) with soft pink accents
- **Responsive Layout**: 1600x950 dual-panel interface
- **Emojis**: Service categories clearly labeled with visual icons
- **Typography**: Modern font hierarchy with Georgia headings and Arial body text
- **Spacing**: Professional padding and margins throughout
- **Cards**: Rounded corners with subtle borders for depth

### UI/UX Improvements
- ✨ Enhanced main screen with header branding
- 📋 Organized form with clear sections
- 📌 Service chips with removable tags
- 📊 Real-time statistics dashboard
- 🎯 Intuitive tab-based service selection
- 🔄 Smooth refresh functionality

## ⚙️ Full Functionality

### Core Features
- **Appointment Management**
  - Create new bookings with customer details
  - Schedule with date and time selection
  - Multiple service selection
  - Automatic price calculation
  - Payment tracking (total + downpayment)
  - Notes field for special requests

- **Dashboard**
  - View all appointments organized by date
  - Real-time statistics (today's appointments, pending payments, revenue)
  - Quick action buttons (Mark Paid, Delete)
  - Empty state messaging
  - Refresh capability

- **Payment Tracking**
  - Total price & status
  - Down payment amount & status
  - Revenue calculations
  - Payment status indicators

### Services Offered
1. **Eyelash Extensions** (9 options: ₱499-₱999)
2. **Keratin & Brow Services** (4 options: ₱150-₱530)
3. **Nail Services** (6 options: ₱150-₱500)

## 🗄️ Database

### Tables
- **appointments**: Stores all booking information with timestamps
  - Customer name, contact, date, time
  - Services, pricing, payment status
  - Down payment tracking
  - Optional notes

### Functions
- `init_db()` - Initialize database schema
- `get_all_appointments()` - Retrieve all bookings
- `add_appointment()` - Create new booking
- `update_appointment_status()` - Update payment status
- `delete_appointment()` - Remove booking
- `get_today_stats()` - Calculate daily metrics

## 🚀 Getting Started

### Requirements
```bash
pip install customtkinter
```

### Running the Application
```bash
python main.py
```

### File Structure
```
Beaute_AdminSystem/
├── main.py              # Application entry point
├── admin.py             # Dashboard interface
├── database.py          # Database management
└── beaute_admin.db      # SQLite database (auto-created)
```

## ✨ Key Improvements Made

### Before
- ❌ Hard-coded date ("May 09, 2026")
- ❌ Minimal error handling
- ❌ Limited form validation
- ❌ Poor default values
- ❌ Basic UI design

### After
- ✅ Dynamic date using current date
- ✅ Comprehensive error handling
- ✅ Full form validation with feedback
- ✅ Smart defaults (today's date)
- ✅ Modern, professional design
- ✅ Enhanced database functions
- ✅ Better UX flow
- ✅ Real-time statistics

## 🎯 Features Breakdown

### Left Panel - Booking Form
1. **Customer Info**: Name & Contact
2. **Date & Time**: Calendar & time pickers
3. **Services**: Tabbed service selection
4. **Selected Services**: Visual chip display
5. **Payment**: Price & payment status
6. **Notes**: Optional special requests
7. **Actions**: Save & Clear buttons

### Right Panel - Dashboard
1. **Statistics Cards**
   - Today's appointments
   - Pending payments
   - Daily revenue
2. **Schedule View**
   - Grouped by date
   - Rich appointment cards
   - Quick actions (Mark Paid, Delete)
3. **Refresh Button**: Update data on demand

## 💡 Usage Tips

- Services auto-calculate total price
- Select multiple services by clicking each one
- Remove services by clicking the ✕ on the chip
- Use "Reset Services" to clear all selections
- "Mark Paid" updates both total and downpayment
- Delete has confirmation to prevent accidents
- Statistics show today's data only
- Notes field supports multiline text

## 🎨 Color Reference

- **Primary**: #5D101D (Dark Maroon)
- **Secondary**: #F9EAEA (Soft Pink)
- **Accent**: #E19191 (Dusty Rose)
- **Success**: #00B669 (Modern Green)
- **Danger**: #FF4B6E (Rose Red)
- **Background**: #FFF9F9 (Off-white)

## 📱 Responsive Design

The application features:
- Dual-panel layout that scales smoothly
- Scrollable panels for content overflow
- Responsive grid layouts
- Touch-friendly button sizing
- Clear visual hierarchy

---

**Created for BEAUTÉ SHOP | Premium Lash & Nails Studio**

Built with ❤️ using CustomTkinter
