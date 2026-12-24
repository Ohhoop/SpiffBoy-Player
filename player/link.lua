local DELAY = 3
local PER_TICK = 4

--- Returns the two ports of a cable that delivers each message a few ticks late and refuses a fifth message in one tick, as the console does.
return function()
    local cable = { queues = { {}, {} }, clock = 0, ports = {} }
    for seat = 1, 2 do
        local port = { sent = 0 }
        function port:isConnected() return true end
        function port:seat() return seat end
        function port:send(message)
            if self.sent >= PER_TICK then
                return false
            end
            self.sent = self.sent + 1
            local queue = cable.queues[3 - seat]
            queue[#queue + 1] = { at = cable.clock + DELAY, message = message }
            return true
        end
        function port:receive()
            local queue = cable.queues[seat]
            if queue[1] and queue[1].at <= cable.clock then
                return table.remove(queue, 1).message
            end
            return nil
        end
        cable.ports[seat] = port
    end
    function cable.advance()
        cable.clock = cable.clock + 1
        cable.ports[1].sent, cable.ports[2].sent = 0, 0
    end
    return cable
end
