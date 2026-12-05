Attribute VB_Name = "UnderwritingReview"
Option Explicit

' Import into a copy saved as XLSM. All release workbooks also run as XLSX.
Public Sub ExportCheckedOverview()
    Dim model As Workbook, audit As Worksheet, cell As Range
    Dim auditRange As Range, requestedPath As Variant

    Set model = ActiveWorkbook
    On Error GoTo Failed
    Set audit = model.Worksheets("Checks")
    Application.CalculateFull
    Select Case model.Worksheets("Overview").Range("A1").Value2
        Case "EXXONMOBIL  /  EQUITY RESEARCH"
            Set auditRange = Union(audit.Range("B5:K9"), audit.Range("B12:B16"))
        Case "EXXONMOBIL  /  PIONEER NATURAL RESOURCES"
            Set auditRange = audit.Range("B5:B9")
        Case "GEMINI  /  SOLAR + STORAGE CREDIT"
            Set auditRange = audit.Range("B5:B19")
        Case Else
            Err.Raise vbObjectError + 501, , "Unrecognized underwriting workbook."
    End Select
    For Each cell In auditRange.Cells
        If IsError(cell.Value) Then
            Err.Raise vbObjectError + 502, , "Formula error at Checks!" & cell.Address(False, False)
        End If
        If Not IsEmpty(cell.Value2) Then
            If Not IsNumeric(cell.Value2) Then
                Err.Raise vbObjectError + 503, , "Expected a numeric reconciliation at " & cell.Address(False, False)
            End If
            If Abs(CDbl(cell.Value2)) > 0.000001 Then
                Err.Raise vbObjectError + 504, , "Open reconciliation at Checks!" & cell.Address(False, False)
            End If
        End If
    Next cell

    requestedPath = Application.GetSaveAsFilename("Underwriting-Overview.pdf", "PDF (*.pdf), *.pdf")
    If VarType(requestedPath) = vbBoolean Then Exit Sub
    With model.Worksheets("Overview")
        .PageSetup.PrintArea = .Range("A1:C" & .Cells(.Rows.Count, "A").End(xlUp).Row).Address
        .PageSetup.Orientation = xlLandscape
        .PageSetup.Zoom = False
        .PageSetup.FitToPagesWide = 1
        .PageSetup.FitToPagesTall = 1
        .ExportAsFixedFormat Type:=xlTypePDF, Filename:=CStr(requestedPath), IgnorePrintAreas:=False
    End With
    Exit Sub

Failed:
    MsgBox Err.Description, vbExclamation, "Underwriting review"
End Sub
