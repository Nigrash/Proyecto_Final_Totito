import os
import graphviz


def _board_to_display(board_str):
    cells = []
    for c in board_str:
        if c == ' ':
            cells.append('·')
        else:
            cells.append(c)
    rows = [
        f"{cells[0]}|{cells[1]}|{cells[2]}",
        f"{cells[3]}|{cells[4]}|{cells[5]}",
        f"{cells[6]}|{cells[7]}|{cells[8]}"
    ]
    return '\n'.join(rows)


def visualize_game_tree(game_tree, board_state, game_id, output_dir="visualizations"):
    os.makedirs(output_dir, exist_ok=True)

    nodes_info, edges_info = game_tree.get_subtree_nodes(board_state, max_depth=1)

    if not nodes_info:
        return None

    dot = graphviz.Digraph(comment=f'Partida {game_id}', format='png')
    dot.attr(
        rankdir='TB',
        bgcolor='#1a1a2e',
        fontcolor='white',
        label=f'Árbol de Juego - Partida: {game_id}',
        labelloc='t',
        fontsize='16',
        fontname='Courier'
    )
    dot.attr('node', fontname='Courier', fontsize='9', style='filled')
    dot.attr('edge', fontname='Courier', fontsize='8', color='#aaaaaa')

    for (nid, board_str, move, player, weight) in nodes_info:
        label = _board_to_display(board_str)
        weight_str = f"peso: {weight:.2f}" if weight != 1.0 else ""

        if player is None:
            color = '#16213e'
            fontcolor = 'white'
        elif player == 'X':
            color = '#c0392b'
            fontcolor = 'white'
        else:
            fontcolor = 'white'
            if weight > 3.0:
                color = '#27ae60'
            elif weight > 1.5:
                color = '#229954'
            elif weight < 0.5:
                color = '#1a5276'
            else:
                color = '#1e8449'

        full_label = f"{label}\n{weight_str}" if weight_str else label
        dot.node(str(nid), label=full_label, fillcolor=color, fontcolor=fontcolor)

    for (parent_id, child_id) in edges_info:
        weight = 1.0
        for (nid, _, _, _, w) in nodes_info:
            if nid == child_id:
                weight = w
                break
        edge_color = '#e74c3c' if weight < 0.5 else ('#2ecc71' if weight > 2.0 else '#aaaaaa')
        dot.edge(str(parent_id), str(child_id),
                 label=f"w:{weight:.2f}",
                 color=edge_color,
                 fontcolor=edge_color)

    filename = f"game_{game_id}"
    filepath = os.path.join(output_dir, filename)
    try:
        rendered = dot.render(filepath, cleanup=True)
        return rendered
    except Exception as e:
        print(f"Error al renderizar: {e}")
        return None


def visualize_btree(btree, output_dir="visualizations", label_suffix=""):
    os.makedirs(output_dir, exist_ok=True)

    dot = graphviz.Digraph(comment='Árbol B - Historial', format='png')
    dot.attr(
        rankdir='TB',
        bgcolor='#0f0e17',
        fontcolor='white',
        label=f'Árbol B (grado {btree.t}) - Historial de Partidas{label_suffix}',
        labelloc='t',
        fontsize='14',
        fontname='Courier'
    )
    dot.attr('node',
             shape='record',
             fontname='Courier',
             fontsize='9',
             style='filled',
             fillcolor='#16213e',
             fontcolor='white',
             color='#4a9eff')
    dot.attr('edge', color='#4a9eff')

    counter = [0]

    def add_node(node, node_id):
        if node is None:
            return
        keys = []
        for i in range(node.n):
            k = node.get_key(i)
            v = node.get_value(i)
            summary = ""
            if v and hasattr(v, 'summary'):
                s = v.summary
                if len(s) > 20:
                    s = s[:20] + "..."
                summary = s
            keys.append(f"<k{i}>{k}\\n{summary}")
        label = " | ".join(keys) if keys else "vacío"
        dot.node(str(node_id), label=f"{{{label}}}")

        if not node.is_leaf:
            for i in range(node.n + 1):
                child = node.get_child(i)
                if child is not None:
                    counter[0] += 1
                    child_id = counter[0]
                    add_node(child, child_id)
                    dot.edge(str(node_id), str(child_id))

    if btree.root:
        add_node(btree.root, 0)

    filename = f"btree_history{label_suffix.replace(' ', '_')}"
    filepath = os.path.join(output_dir, filename)
    try:
        rendered = dot.render(filepath, cleanup=True)
        return rendered
    except Exception as e:
        print(f"Error al renderizar árbol B: {e}")
        return None
