# 🔄 SHAREPOINT MIGRATION GUIDE

**For OPTION 1 + OPTION 3 Implementation**

---

## 📋 NEW SHAREPOINT COLUMNS FOR "Sessions" LIST

These columns need to be added to your existing **Sessions** SharePoint list.

### Column Definitions

| Column Name | Type | Required | Description |
|---|---|---|---|
| `AdminNotes` | Text (multiple lines) | No | Notes from admin explaining the session proposal |
| `FormatorNotes` | Text (multiple lines) | No | Reason formateur refused the session |
| `DateProposed` | DateTime | No | When the session was proposed (OPTION 1) |
| `DateResponded` | DateTime | No | When formateur accepted/rejected (OPTION 1) |
| `RequestStatus` | Choice | No | Status of proposal: 'pending', 'accepted', 'rejected' |

### Detailed Configuration

#### AdminNotes
```
Field Type: Multiple lines of text
Rich text: No
Required: No
Default value: (empty)
Column validation: None
```

#### FormatorNotes
```
Field Type: Multiple lines of text
Rich text: No
Required: No
Default value: (empty)
Column validation: None
```

#### DateProposed
```
Field Type: Date and Time
Date and time format: [your locale]
Required: No
Default value: (empty)
Column validation: None
```

#### DateResponded
```
Field Type: Date and Time
Date and time format: [your locale]
Required: No
Default value: (empty)
Column validation: None
```

#### RequestStatus
```
Field Type: Choice
Choices:
  - pending
  - accepted
  - rejected
Allow "Fill-in" choices: No
Required: No
Default value: (empty)
Column validation: None
```

---

## 🆕 NEW SHAREPOINT LISTS

### 1. FormatorBadges List
**Purpose**: Track badge awards to formateurs

#### Columns
| Column | Type | Required | Description |
|---|---|---|---|
| Title | Text | Yes (auto) | Badge ID |
| FormatorId | Number | Yes | ID of formateur |
| BadgeType | Choice | Yes | Badge type (BRONZE, SILVER, etc.) |
| DateAwarded | DateTime | Yes | When badge was earned |
| Description | Text | No | Badge description |
| DisplayOrder | Number | No | Sort order in UI |

#### Configuration Script
```json
{
  "ListName": "FormatorBadges",
  "Fields": [
    {
      "Name": "FormatorId",
      "Type": "Integer",
      "Required": true
    },
    {
      "Name": "BadgeType",
      "Type": "Choice",
      "Choices": ["BRONZE", "SILVER", "GOLD", "PLATINUM", "EXCELLENCE", "ENGAGEMENT"],
      "Required": true
    },
    {
      "Name": "DateAwarded",
      "Type": "DateTime",
      "Required": true
    },
    {
      "Name": "Description",
      "Type": "Text",
      "Required": false
    },
    {
      "Name": "DisplayOrder",
      "Type": "Integer",
      "Required": false
    }
  ]
}
```

### 2. FormatorRewards List
**Purpose**: Track reward budget earned by formateurs

#### Columns
| Column | Type | Required | Description |
|---|---|---|---|
| Title | Text | Yes (auto) | Reward ID |
| FormatorId | Number | Yes | ID of formateur |
| SessionId | Number | Yes | Related session |
| BudgetAmount | Currency | Yes | Amount earned (€) |
| RedemptionType | Choice | No | How budget used |
| DateRedeemed | DateTime | No | When redeemed |
| IsRedeemed | Yes/No | No | Has it been used? |

#### Configuration Script
```json
{
  "ListName": "FormatorRewards",
  "Fields": [
    {
      "Name": "FormatorId",
      "Type": "Integer",
      "Required": true
    },
    {
      "Name": "SessionId",
      "Type": "Integer",
      "Required": true
    },
    {
      "Name": "BudgetAmount",
      "Type": "Currency",
      "Required": true
    },
    {
      "Name": "RedemptionType",
      "Type": "Choice",
      "Choices": ["training", "equipment", "timeoff"],
      "Required": false
    },
    {
      "Name": "DateRedeemed",
      "Type": "DateTime",
      "Required": false
    },
    {
      "Name": "IsRedeemed",
      "Type": "Boolean",
      "Required": false
    }
  ]
}
```

---

## 🛠️ MANUAL SETUP STEPS

If you can't run automatic scripts, follow these steps:

### Step 1: Add Columns to Sessions List
1. Go to **SharePoint** → **SkillFlow Site**
2. Open **Sessions** list
3. Click **+ Add column**
4. Create each column:
   - AdminNotes (Multiple lines)
   - FormatorNotes (Multiple lines)
   - DateProposed (DateTime)
   - DateResponded (DateTime)
   - RequestStatus (Choice)

### Step 2: Create FormatorBadges List
1. Click **New** → **List**
2. Name: `FormatorBadges`
3. Add columns:
   - FormatorId (Number)
   - BadgeType (Choice)
   - DateAwarded (DateTime)
   - Description (Text)
   - DisplayOrder (Number)

### Step 3: Create FormatorRewards List
1. Click **New** → **List**
2. Name: `FormatorRewards`
3. Add columns:
   - FormatorId (Number)
   - SessionId (Number)
   - BudgetAmount (Currency)
   - RedemptionType (Choice)
   - DateRedeemed (DateTime)
   - IsRedeemed (Yes/No)

---

## 🔧 AUTOMATED SETUP (PowerShell)

Use this script to automate column creation:

```powershell
# Set your SharePoint site
$SiteUrl = "https://yourorganization.sharepoint.com/sites/skillflow"
$conn = Connect-PnPOnline -Url $SiteUrl -Interactive

# Add columns to Sessions list
Add-PnPField -List "Sessions" -DisplayName "AdminNotes" -InternalName "AdminNotes" -Type Note
Add-PnPField -List "Sessions" -DisplayName "FormatorNotes" -InternalName "FormatorNotes" -Type Note
Add-PnPField -List "Sessions" -DisplayName "DateProposed" -InternalName "DateProposed" -Type DateTime
Add-PnPField -List "Sessions" -DisplayName "DateResponded" -InternalName "DateResponded" -Type DateTime

# Add choice field RequestStatus
$choice = New-Object "System.Collections.Generic.List[string]"
$choice.Add("pending")
$choice.Add("accepted")
$choice.Add("rejected")
Add-PnPField -List "Sessions" -DisplayName "RequestStatus" -InternalName "RequestStatus" -Type Choice -Choices $choice

# Create FormatorBadges list
New-PnPList -Title "FormatorBadges" -Template GenericList
Add-PnPField -List "FormatorBadges" -DisplayName "FormatorId" -InternalName "FormatorId" -Type Integer
Add-PnPField -List "FormatorBadges" -DisplayName "BadgeType" -InternalName "BadgeType" -Type Choice -Choices @("BRONZE", "SILVER", "GOLD", "PLATINUM", "EXCELLENCE", "ENGAGEMENT")
Add-PnPField -List "FormatorBadges" -DisplayName "DateAwarded" -InternalName "DateAwarded" -Type DateTime
Add-PnPField -List "FormatorBadges" -DisplayName "Description" -InternalName "Description" -Type Text
Add-PnPField -List "FormatorBadges" -DisplayName "DisplayOrder" -InternalName "DisplayOrder" -Type Integer

# Create FormatorRewards list
New-PnPList -Title "FormatorRewards" -Template GenericList
Add-PnPField -List "FormatorRewards" -DisplayName "FormatorId" -InternalName "FormatorId" -Type Integer
Add-PnPField -List "FormatorRewards" -DisplayName "SessionId" -InternalName "SessionId" -Type Integer
Add-PnPField -List "FormatorRewards" -DisplayName "BudgetAmount" -InternalName "BudgetAmount" -Type Currency
Add-PnPField -List "FormatorRewards" -DisplayName "RedemptionType" -InternalName "RedemptionType" -Type Choice -Choices @("training", "equipment", "timeoff")
Add-PnPField -List "FormatorRewards" -DisplayName "DateRedeemed" -InternalName "DateRedeemed" -Type DateTime
Add-PnPField -List "FormatorRewards" -DisplayName "IsRedeemed" -InternalName "IsRedeemed" -Type Boolean

Write-Host "✅ All columns and lists created successfully!"
```

---

## 📊 DATA MIGRATION (Existing Sessions)

### Action: Existing Sessions Remain Unchanged
**No migration needed!**

- Existing sessions keep their current status ("Programmée")
- New columns are optional (nullable)
- New workflow only applies to **newly created** sessions

### Impact Analysis
| Item | Impact | Action |
|---|---|---|
| Active Sessions | None | Keep running normally |
| Completed Sessions | None | No changes |
| Formateurs | None | Can use new features for future sessions |
| Reporting | Enhanced | New fields available for new sessions |

---

## 🔍 VERIFICATION CHECKLIST

After migration, verify:

- [ ] Sessions list has 5 new columns
  - [ ] AdminNotes (Text, nullable)
  - [ ] FormatorNotes (Text, nullable)
  - [ ] DateProposed (DateTime, nullable)
  - [ ] DateResponded (DateTime, nullable)
  - [ ] RequestStatus (Choice, nullable)

- [ ] FormatorBadges list created with 5 columns
  - [ ] FormatorId (Integer)
  - [ ] BadgeType (Choice with 6 options)
  - [ ] DateAwarded (DateTime)
  - [ ] Description (Text)
  - [ ] DisplayOrder (Integer)

- [ ] FormatorRewards list created with 6 columns
  - [ ] FormatorId (Integer)
  - [ ] SessionId (Integer)
  - [ ] BudgetAmount (Currency)
  - [ ] RedemptionType (Choice with 3 options)
  - [ ] DateRedeemed (DateTime)
  - [ ] IsRedeemed (Yes/No)

- [ ] PnPService.initializeLists() runs without errors
  - [ ] Logs show lists verified/created
  - [ ] No permission errors

---

## 🚨 ROLLBACK PLAN

If something goes wrong:

### Option A: Delete New Lists
```powershell
Remove-PnPList -Identity "FormatorBadges"
Remove-PnPList -Identity "FormatorRewards"
```

### Option B: Remove New Columns from Sessions
```powershell
$conn = Connect-PnPOnline -Url $SiteUrl -Interactive

# Remove columns one by one
$fields = @("AdminNotes", "FormatorNotes", "DateProposed", "DateResponded", "RequestStatus")
foreach ($field in $fields) {
    Remove-PnPField -List "Sessions" -Identity $field -Force
}
```

### Option C: Full Restore
- Restore Sessions list from SharePoint backup
- Existing items unaffected (new columns only removed)

---

## 📝 POST-MIGRATION VALIDATION

### 1. Test Data Creation
```typescript
// Test creating a session with new fields
const newSession = await SessionService.createSession({
  FormationTitre: 'Test Session',
  FormateurId: 123,
  DateDebut: '2026-04-22',
  DateFin: '2026-04-22',
  // ... other fields
});

console.log('✅ New session created with status: Proposée');
console.log('✅ RequestStatus set to: pending');
```

### 2. Test Badge System
```typescript
// Test badge calculation
const badges = await FormatorBadgeService.calculateBadgesForFormator(formateurId);
console.log(`✅ Found ${badges.length} badges for formateur`);
```

### 3. Test UI Components
```typescript
// Components should render without errors
<SessionRequestCard session={testSession} formateurId={123} />
<BadgesDisplay formateurId={123} formateurEmail="test@company.com" />
```

---

## 🎯 TESTING SCENARIOS

### Scenario 1: Create & Accept Session
```
1. Admin creates session → Status = 'Proposée' ✅
2. Formateur sees in pending → SessionRequestCard displays ✅
3. Formateur clicks Accept → Status = 'Programmée' ✅
4. DateResponded populated ✅
5. RequestStatus = 'accepted' ✅
```

### Scenario 2: Create & Reject Session
```
1. Admin creates session → Status = 'Proposée' ✅
2. Formateur sees in pending ✅
3. Formateur clicks Reject + enters reason ✅
4. Status = 'Refusée' ✅
5. FormatorNotes saved ✅
6. Power Automate W2b triggered ✅
```

### Scenario 3: Complete Session & Calculate Rewards
```
1. Session completed ✅
2. FormatorBadgeService calculates reward ✅
3. Budget added to FormatorRewards list ✅
4. Badge thresholds checked ✅
5. New badges added to FormatorBadges ✅
6. BadgesDisplay shows updated stats ✅
```

---

## 📞 TROUBLESHOOTING

### Issue: Columns Not Appearing
**Solution**:
- Refresh SharePoint page (Ctrl+F5)
- Clear browser cache
- Wait 5 minutes for replication

### Issue: New Lists Not Visible
**Solution**:
- Verify you have site admin permissions
- Run PnPService.initializeLists() again
- Check browser console for errors

### Issue: Choice Field Wrong Values
**Solution**:
- Delete field
- Recreate with exact choices (case-sensitive)
- Verify: pending, accepted, rejected (lowercase)

### Issue: Currency Field Issues
**Solution**:
- Ensure regional settings correct
- Use € (Euro) symbol
- Budget amounts should be positive numbers

---

**Migration Status**: Ready to proceed  
**Last Updated**: April 19, 2026
