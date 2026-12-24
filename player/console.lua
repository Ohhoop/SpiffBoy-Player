local WIDTH, HEIGHT = 180, 120

local UNPLUGGED = {
    isConnected = function() return false end,
    seat = function() return nil end,
    send = function() return false end,
    receive = function() return nil end,
}

--- Returns a copy of a save and of the tables it holds.
local function copyOf(value)
    if type(value) ~= "table" then
        return value
    end
    local copy = {}
    for key, inner in pairs(value) do
        copy[key] = copyOf(inner)
    end
    return copy
end

--- Returns the drawing surface of a console: it keeps the draw calls of the frame under way in console.frame.
local function surfaceOf(console)
    local function keep(...)
        console.frame[#console.frame + 1] = { ... }
    end
    return {
        drawRect = function(_, ...) keep("R", ...) end,
        drawSubTexture = function(_, texture, ...) keep("S", texture.file, ...) end,
        drawTextureScaled = function(_, texture, ...) keep("T", texture.file, ...) end,
        drawTextureAllPoint = function(_, texture, ...) keep("P", texture.file, ...) end,
        setStencilRect = function() end,
        clearStencilRect = function() end,
    }
end

local player = {}

--- Loads a cartridge from its folder and switches on a console with it: its seed, its save and the port of its cable, or nil without one.
function player.start(folder, id, seed, save, port)
    require(folder .. "/Definition")
    require(folder .. "/Game")
    local definition = assert(SpiffBoy.Cartridges.byId(id), "no cartridge registered as " .. id)
    local gameClass = assert(SpiffBoy.Cartridges.resolveGame(definition), "no game class named " .. tostring(definition.game))
    local console = { frame = {}, save = nil, crash = nil }
    local screen = SpiffBoyScreen.new(surfaceOf(console), WIDTH, HEIGHT)
    screen:setPalette(SpiffBoy.Cartridges.SHADES)
    screen:setWholePixels(true)
    screen:setPlacement(0, 0, 1)
    local chip = SpiffBoyChip.new()
    chip:boot()
    local sequencer = SpiffBoySequencer.new(chip, SpiffBoy.Tunes.set(id))
    local art = SpiffBoy.Textures.folder(SpiffBoy.Textures.cartridgeFolder(definition), definition.art, true)
    console.chip = chip
    console.input = SpiffBoyInputState.new()
    console.runtime = SpiffBoyRuntime.new(screen)
    console.runtime:start(gameClass, {
        seed = seed, definition = definition, art = art, chip = chip, sequencer = sequencer, link = port or UNPLUGGED, save = save,
        persist = function(written) console.save = copyOf(written) end,
    })
    console.runtime:setDevices({ sequencer, chip })
    return console
end

--- Plays one tick with the buttons held and pressed.
function player.tick(console, held, pressed)
    local input, runtime = console.input, console.runtime
    if not runtime.crash then
        input:clearHeld()
        for _, key in ipairs(held) do
            input.held[key] = true
        end
        for _, key in ipairs(pressed) do
            input:tap(key)
        end
        runtime:advance({ input }, false, 1)
    end
end

--- Draws the frame under way into console.frame.
function player.draw(console)
    if not console.runtime.crash then
        console.frame = {}
        console.runtime:draw()
    end
end

--- Returns the error that stopped a console, or nil.
function player.crash(console)
    local crash = console.runtime.crash
    return crash and (crash.stage .. ": " .. crash.message)
end

--- Returns what each voice of the chip of a console puts out: on, sound, pitch and level.
function player.voices(console)
    local out = {}
    for i, voice in ipairs(console.chip.voices) do
        out[i] = { voice.on, voice.sound, voice.pitch, voice.gain }
    end
    return out
end

return player
