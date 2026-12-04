Attribute VB_Name = "SpoolPart"
' =====================================================================
'  SolidWorks VBA macro - flanged spool part with stepped blind bore
'
'  How to run:
'    Tools > Macro > New...  (save as SpoolPart.swp)
'    In the VBA editor: File > Import File... > select this .bas
'    (or paste this code into the module), then press F5 / run "main".
'
'  All dimensions below are in mm. Values marked (measured) come from
'  the reference screenshots; the rest are estimates - edit as needed.
'  Target volume from reference: 14029.31 mm^3
' =====================================================================
Option Explicit

' ---- Flanges (two identical rounded squares) ----
Const FLANGE_W As Double = 32#        ' square width (estimate)
Const FLANGE_R As Double = 5#         ' corner radius (estimate)
Const FLANGE_T As Double = 8.5        ' thickness of each flange (estimate)

' ---- Neck between flanges ----
Const NECK_D As Double = 21#          ' neck outer diameter (estimate)
Const NECK_GAP As Double = 6.5        ' gap between flanges (estimate)

' ---- Stepped blind bore from the top ----
Const BORE1_R As Double = 10.1739     ' upper bore radius (measured)
Const BORE1_DEPTH As Double = 8#      ' upper bore depth (estimate)
Const BORE2_R As Double = 8.013       ' lower bore radius (measured)
Const BORE_DEPTH As Double = 21.3     ' total bore depth from top (measured)
Const BORE_FILLET As Double = 1.5     ' fillet at bore bottom (estimate)

' ---- Internal groove in upper bore (set GROOVE_W = 0 to skip) ----
Const GROOVE_R As Double = 11#        ' groove outer radius (estimate)
Const GROOVE_TOP As Double = 2#       ' groove start depth from top (estimate)
Const GROOVE_W As Double = 1.5        ' groove width (estimate)

Const PI As Double = 3.14159265358979
Const MM As Double = 0.001            ' API works in meters

Dim swApp As Object
Dim swModel As Object

Sub main()
    Set swApp = Application.SldWorks

    Dim tmpl As String
    tmpl = swApp.GetUserPreferenceStringValue(8)   ' swDefaultTemplatePart
    If tmpl = "" Then
        MsgBox "No default part template is set." & vbCrLf & _
               "Tools > Options > Default Templates", vbExclamation
        Exit Sub
    End If

    Set swModel = swApp.NewDocument(tmpl, 0, 0, 0)
    If swModel Is Nothing Then
        MsgBox "Could not create a new part.", vbExclamation
        Exit Sub
    End If

    Dim sm As Object, fm As Object
    Set sm = swModel.SketchManager
    Set fm = swModel.FeatureManager
    sm.AddToDB = True
    sm.DisplayWhenAdded = False

    ' Locale-independent: 1st/2nd ref plane = Front/Top
    Dim frontPlane As Object, topPlane As Object
    Set frontPlane = GetRefPlane(1)
    Set topPlane = GetRefPlane(2)

    Dim H As Double
    H = 2 * FLANGE_T + NECK_GAP                    ' total height

    Dim f As Object

    ' ---- 1. Bottom flange ----
    swModel.ClearSelection2 True
    topPlane.Select2 False, 0
    sm.InsertSketch True
    DrawRoundedSquare sm
    Set f = Extrude(fm, FLANGE_T)
    If f Is Nothing Then GoTo Failed
    f.Name = "Bottom Flange"

    ' ---- 2. Neck (from base up to underside of top flange) ----
    swModel.ClearSelection2 True
    topPlane.Select2 False, 0
    sm.InsertSketch True
    sm.CreateCircleByRadius 0, 0, 0, NECK_D / 2 * MM
    Set f = Extrude(fm, FLANGE_T + NECK_GAP)
    If f Is Nothing Then GoTo Failed
    f.Name = "Neck"

    ' ---- 3. Reference plane for top flange ----
    swModel.ClearSelection2 True
    topPlane.Select2 False, 0
    fm.InsertRefPlane 8, (FLANGE_T + NECK_GAP) * MM, 0, 0, 0, 0   ' distance
    Dim upPlane As Object
    Set upPlane = swModel.FeatureByPositionReverse(0)
    upPlane.Name = "Top Flange Plane"

    ' ---- 4. Top flange ----
    swModel.ClearSelection2 True
    upPlane.Select2 False, 0
    sm.InsertSketch True
    DrawRoundedSquare sm
    Set f = Extrude(fm, FLANGE_T)
    If f Is Nothing Then GoTo Failed
    f.Name = "Top Flange"

    ' ---- 5. Stepped blind bore (revolve cut on Front plane) ----
    swModel.ClearSelection2 True
    frontPlane.Select2 False, 0
    sm.InsertSketch True

    Dim yTop As Double, yStep As Double, yBot As Double
    yTop = H
    yStep = H - BORE1_DEPTH
    yBot = H - BORE_DEPTH

    sm.CreateCenterLine 0, 0, 0, 0, (H + 5) * MM, 0

    ' half-section profile, clockwise from axis at the top
    Dim r1 As Double, r2 As Double, rf As Double
    r1 = BORE1_R: r2 = BORE2_R: rf = BORE_FILLET

    Ln sm, 0, yTop, r1, yTop
    If GROOVE_W > 0 Then
        Ln sm, r1, yTop, r1, yTop - GROOVE_TOP
        Ln sm, r1, yTop - GROOVE_TOP, GROOVE_R, yTop - GROOVE_TOP
        Ln sm, GROOVE_R, yTop - GROOVE_TOP, GROOVE_R, yTop - GROOVE_TOP - GROOVE_W
        Ln sm, GROOVE_R, yTop - GROOVE_TOP - GROOVE_W, r1, yTop - GROOVE_TOP - GROOVE_W
        Ln sm, r1, yTop - GROOVE_TOP - GROOVE_W, r1, yStep
    Else
        Ln sm, r1, yTop, r1, yStep
    End If
    Ln sm, r1, yStep, r2, yStep
    Ln sm, r2, yStep, r2, yBot + rf
    sm.CreateArc (r2 - rf) * MM, (yBot + rf) * MM, 0, _
                 r2 * MM, (yBot + rf) * MM, 0, _
                 (r2 - rf) * MM, yBot * MM, 0, -1
    Ln sm, r2 - rf, yBot, 0, yBot
    Ln sm, 0, yBot, 0, yTop

    Set f = fm.FeatureRevolve2(True, True, False, True, False, False, _
                               0, 0, 2 * PI, 0, False, False, 0, 0, _
                               0, 0, 0, True, True, True)
    If f Is Nothing Then GoTo Failed
    f.Name = "Stepped Bore"

    ' ---- Finish ----
    sm.AddToDB = False
    sm.DisplayWhenAdded = True
    swModel.ClearSelection2 True
    upPlane.Select2 False, 0
    swModel.BlankRefGeom
    swModel.ClearSelection2 True
    swModel.ShowNamedView2 "", 7                   ' isometric
    swModel.ViewZoomtofit2
    swModel.ForceRebuild3 False

    Dim mp As Object, vol As Double
    Set mp = swModel.Extension.CreateMassProperty
    If Not mp Is Nothing Then vol = mp.Volume * 1E+09

    MsgBox "Done." & vbCrLf & _
           "Volume = " & Format(vol, "0.00") & " mm^3" & vbCrLf & _
           "Target = 14029.31 mm^3", vbInformation
    Exit Sub

Failed:
    sm.AddToDB = False
    sm.DisplayWhenAdded = True
    MsgBox "A feature failed to build. Check the dimensions at the top of the macro.", vbExclamation
End Sub

' Rounded square centered on the sketch origin
Private Sub DrawRoundedSquare(sm As Object)
    Dim a As Double, r As Double
    a = FLANGE_W / 2: r = FLANGE_R

    Ln sm, -a + r, -a, a - r, -a
    Ln sm, a, -a + r, a, a - r
    Ln sm, a - r, a, -a + r, a
    Ln sm, -a, a - r, -a, -a + r

    Arc sm, a - r, -a + r, a - r, -a, a, -a + r
    Arc sm, a - r, a - r, a, a - r, a - r, a
    Arc sm, -a + r, a - r, -a + r, a, -a, a - r
    Arc sm, -a + r, -a + r, -a, -a + r, -a + r, -a
End Sub

Private Sub Ln(sm As Object, x1 As Double, y1 As Double, x2 As Double, y2 As Double)
    sm.CreateLine x1 * MM, y1 * MM, 0, x2 * MM, y2 * MM, 0
End Sub

' Counter-clockwise arc (all args in mm)
Private Sub Arc(sm As Object, xc As Double, yc As Double, _
                x1 As Double, y1 As Double, x2 As Double, y2 As Double)
    sm.CreateArc xc * MM, yc * MM, 0, x1 * MM, y1 * MM, 0, x2 * MM, y2 * MM, 0, 1
End Sub

' Blind extrude of the active sketch, depth in mm
Private Function Extrude(fm As Object, depth As Double) As Object
    Set Extrude = fm.FeatureExtrusion2(True, False, False, 0, 0, depth * MM, 0, _
                                       False, False, False, False, 0, 0, _
                                       False, False, False, False, _
                                       True, True, True, 0, 0, False)
End Function

' n-th reference plane in the tree (1 = Front, 2 = Top, 3 = Right)
Private Function GetRefPlane(n As Integer) As Object
    Dim f As Object, k As Integer
    Set f = swModel.FirstFeature
    Do While Not f Is Nothing
        If f.GetTypeName2 = "RefPlane" Then
            k = k + 1
            If k = n Then
                Set GetRefPlane = f
                Exit Function
            End If
        End If
        Set f = f.GetNextFeature
    Loop
End Function
