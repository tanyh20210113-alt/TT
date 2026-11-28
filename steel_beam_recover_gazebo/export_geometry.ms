(
    local root = getFilenamePath (getSourceFileName())
    local report = createFile (root + "scene_inventory.txt")
    try (
        setSilentMode true
        loadMaxFile ("C:/Users/Administrator/Desktop/steel beam_recover.max") useFileUnits:true quiet:true
        local meter = units.decodeValue "1m"
        format "System unit: %; scale: %; units per meter: %\n" units.SystemType units.SystemScale meter to:report
        local out = createFile (root + "raw_geometry.obj")
        local offset = 0
        for node in geometry do (
            try (
                format "NODE: %; class: %; base: %; hidden: %\n" node.name (classOf node) (classOf node.baseObject) node.isHidden to:report
                format "Bounds: %; transform: %; children: %\n" (nodeGetBoundingBox node (matrix3 1)) node.objectTransform node.children.count to:report
                if (classOf node.baseObject == Plane) do (format "SKIP: background plane\n" to:report; continue)
                if (classOf node == LinkComposite) do (format "SKIP: non-mesh CAD hierarchy parent\n" to:report; continue)
                local m = snapshotAsMesh node
                if m == undefined do (
                    format "Snapshot unavailable; attempting node mesh\n" to:report
                    m = copy node.mesh
                )
                format "Object: %; class: %; hidden: %; vertices: %; faces: %\n" node.name (classOf node) node.isHidden m.numverts m.numfaces to:report
                format "First snapshot vertex: %\n" (getVert m 1) to:report
                format "o object_%\n" node.handle to:out
                local bounds = nodeGetBoundingBox node (matrix3 1)
                for i = 1 to m.numverts do (
                    local worldPoint = getVert m i
                    for axis = 1 to 3 do (
                        if worldPoint[axis] < bounds[1][axis]-0.1 or worldPoint[axis] > bounds[2][axis]+0.1 do throw "Snapshot coordinate outside world bounding box"
                    )
                    local p = worldPoint / meter
                    format "v % % %\n" p.x p.y p.z to:out
                )
                for i = 1 to m.numfaces do (
                    local f = getFace m i
                    format "f % % %\n" ((f.x as integer)+offset) ((f.y as integer)+offset) ((f.z as integer)+offset) to:out
                )
                offset += m.numverts
                delete m
            ) catch (format "OBJECT ERROR: %\n" (getCurrentException()) to:report)
        )
        close out
        for node in shapes do format "SKIPPED SHAPE: %; class: %; renderable: %\n" node.name (classOf node) node.renderable to:report
        format "EXPORT COMPLETE\n" to:report
    ) catch (format "ERROR: %\n" (getCurrentException()) to:report)
    close report
)

