import { createSocket } from "./socket_helper.js";
import { updateLeaderboard } from "/static/leaderboard/js/update_leaderboard_look.js";
import { updateTable } from "/static/groups/js/staff/update_groups.js";

createSocket("/ws/leaderboard/", (data) => {
    updateLeaderboard(data);
    updateTable(data);
});