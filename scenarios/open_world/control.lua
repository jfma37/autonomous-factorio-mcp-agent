util = require("util")

script.on_nth_tick(1, function()
  game.speed = 4
  script.on_nth_tick(1, nil)
end)
