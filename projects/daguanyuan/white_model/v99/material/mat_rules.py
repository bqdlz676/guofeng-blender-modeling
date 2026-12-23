# -*- coding: utf-8 -*-
import re

def classify(name, colls):
    n = name
    cs = set(colls)
    low = n.lower()
    # --- 水体 / 地形 ---
    if n in ('Water_Lake',) or 'Water_OuterChannel' in n:
        return 'water'
    if n == 'Terrain_Main':
        return 'terrain'
    if 'Plots' in n and n.startswith('DX_'):
        return 'field'
    if 'Haystack' in n:
        return 'hay'
    if 'MossSlab' in n or 'IsletMoss' in n:
        return 'rock_moss'
    if 'PebbleShoal' in n:
        return 'pebble'
    # --- 园路底床 ---
    if '园路_连续底床' in cs or n.endswith('_Bed_v94'):
        return 'path_bed'
    # --- 水岸 / 植物（优先于岩石） ---
    if 'RockPlant' in n or 'RockfootPlant' in n:
        return 'grass'
    if 'LotusPatch' in n:
        return 'lotus_leaf'
    if 'Lotus' in n and not n.startswith('Pv38'):
        return 'lotus_leaf'
    if 'BambooBridge' in n:
        return 'wood_warm'
    if 'Bamboo' in n:
        return 'bamboo'
    if any(k in n for k in ['Calamus','WaterGrass','Reed']):
        return 'reed'
    if 'WillowGrass' in n:
        return 'grass'
    if any(k in n for k in ['WillowHi','WillowTree']):
        return 'willow_leaf'
    if 'ChrysCluster' in n or 'Chrysanthemum' in n:
        return 'flower_yellow'
    if 'Peony' in n:
        return 'peony'
    if any(k in n for k in ['Blossom','VaseFlowers']):
        if any(k in n for k in ['Pear','Locust']):
            return 'blossom_white'
        return 'blossom_pink'
    if any(k in n for k in ['Tree','Pine','Cypress']):
        # 整树合并网格，后续按面拆皮/冠
        if 'Willow' in n:
            return 'willow_leaf'
        return 'tree_split'
    if any(k in n for k in ['Shrub','BajiaoLush','BananaShrub','ShoreBankShrub','ShrubPatch','PottedShrub','Vines','Climbing','VineCurtains','WildGrass','Fern','FenceGrass','FenceWeed','ShorePlant','BankPlant','Brier']):
        return 'shrub'
    if 'PlantPot' in n:
        return 'ceramic'
    # --- 山石 ---
    if 'Taihu' in n or 'RockScreen' in n:
        return 'taihu'
    if any(k in n for k in ['Rock','Boulder','SummitRock','ShoalRock','Rockery']):
        # 排除已处理的 Plant 名称
        return 'rock'
    # --- 金工 / 灯 / 室内陈设 ---
    if 'DoorKnocker' in n or 'DoorStud' in n or 'Hardware' in n:
        return 'bronze'
    if 'Buddha' in n:
        return 'gold'
    if 'Knocker' in n or 'Stud' in n:
        return 'bronze'
    if 'StoneLantern' in n:
        return 'stone_base'
    if 'Lantern' in n or 'DeckLamp' in n or 'LotusLampBase' in n:
        return 'lantern'
    if 'Curtain' in n or 'XiangCurtain' in n or 'WindowGauze' in n:
        return 'fabric_teal' if 'Xiang' in n else 'fabric_cream'
    if 'Rug' in n or 'Cushion' in n or 'TableSkirt' in n:
        return 'fabric_red' if ('Rug' in n or 'Cushion' in n) else 'fabric_cream'
    if ('Scroll' in n and 'RidgeScroll' not in n and 'ScrollPot' not in n) or 'WineBanner' in n:
        return 'paper'
    if any(k in n for k in ['Bookshelf','TableChairs','Couch','Desk','Bed','DressingRack','Birdcage','BonsaiStand','TeaScreen','IncenseStand','Chess','Qin','Screen','Mill']):
        if 'Screen' in n and 'TeaScreen' not in n:
            return 'wood_dark'
        return 'wood_warm'
    if 'Vase' in n or 'Ceramic' in n or 'Offerings' in n or 'ScrollPot' in n:
        return 'ceramic'
    if 'AltarBase' in n or 'StoneAltar' in n:
        return 'stone_base'
    if 'StoneDrumStools' in n or 'StonePlanter' in n:
        return 'stone_base'
    if 'Chrysanthemum' in n:
        return 'flower_yellow'
    if 'Baskets' in n or 'Woodpile' in n or 'WoodLanding' in n or 'CrabBanquet' in n or 'PoetrySet' in n:
        return 'wood_warm'
    if 'Chicken' in n or 'Dog' in n:
        return 'fabric_cream' if 'Chicken' in n else 'wood_warm'
    if 'DoorKnockers' in n or 'Studs' in n:
        return 'bronze'
    # --- 建筑瓦作/木作/墙作 ---
    if 'Roof_timber' in n:
        return 'wood_dark'
    if any(k in n for k in ['RoofTile','EaveDrip','RidgeScroll','RidgeOrnament','Chiwen','Finial']):
        if any(k in n for k in ['Scroll','Ornament','Chiwen','Finial']):
            return 'roof_ridge'
        return 'roof_tile'
    if n.endswith('_Roof') or n.endswith('Roof') or 'Roof_' in n or '_Roof' in n:
        if 'Timber' in n or 'Frame' in n:
            return 'wood_dark'
        return 'roof_tile'
    if 'Ridge' in n:
        return 'roof_ridge'
    if 'ColumnBase' in n or 'Column_Bases' in n:
        return 'stone_base'
    if 'Columns' in n or n.endswith('_Columns'):
        return 'column_red'
    if any(k in n for k in ['Beams','Brackets','Guahuo','Queti','BeamRelief','Railing','Railings','LatticePartition','Openings','DoorFrame','GateFrame']):
        return 'wood_red'
    if 'Window' in n:
        return 'wood_warm'
    if 'wall_Trim' in n or n.endswith('_Trim'):
        return 'stone_base'
    if 'HiWall' in n or 'LoWall' in n or 'Quoin' in n or 'Coping' in n:
        return 'stone_wall'
    if 'Walls' in n or '_Wall' in n or 'wall_Wall' in n or 'FlankWalls' in n or 'Yingbi' in n:
        return 'plaster'
    if 'BrickWeave' in n:
        return 'brick'
    # --- 台基 / 铺装 / 栏板 / 台阶 ---
    if any(k in n for k in ['MainBase','HallBase','HutEBase','HutWBase','WingBase','SlimBase','BaseTrim','Beads','Chishou','Pv38_Lotus','Pv39','Pv41','Pv42','Platform','GatePodium','Threshold','FrontSteps','HorseStones','DrumStones','MenZan','HitchingPosts','StoneLion','Plaza','Pave','Stair','Bal_','Balustrade','Landing','Curb','Apron','Bridge','Sluice','ForbiddenSteps','Step']):
        if any(k in n for k in ['PaveHiF','PaveLoF','PaveDais','LandingSlab','Path_']):
            return 'stone_pave'
        if any(k in n for k in ['Fence']):
            return 'wood_warm'
        if 'Gate' in n and 'Podium' not in n and 'Steps' not in n:
            return 'wood_red'
        return 'stone_base'
    if n.startswith('Path_') or n.endswith('_Path') or '_Path_' in n or n.startswith('SouthEntry_Path') or n.startswith('Corr_'):
        return 'stone_pave' if not n.startswith('Corr_') else 'wood_red'
    if 'Fence' in n:
        return 'wood_warm'
    if 'Gate' in n:
        return 'wood_red'
    if 'Archway' in n or 'Paifang' in n:
        return 'archway_special'
    if 'ScaleRef' in n or '临时' in cs:
        return 'fabric_cream'
    if 'Path' in n:
        return 'stone_pave'

    # --- 补充类别（第二轮穷举） ---
    if n.startswith('Gable_'):
        return 'gold' if 'Boss' in n else 'wood_red'
    if any(k in n for k in ['Corridor','WaterDeck','Privy','DutyRoom','SV_Row_North_Base','SV_Row_South_Base']):
        return 'arch_split'
    if any(k in n for k in ['FlowerTomb']):
        return 'rock_moss'
    if 'FallenPetals' in n:
        return 'blossom_pink'
    if any(k in n for k in ['Flower']) and 'Tools' not in n:
        return 'flower_yellow'
    if 'Begonia' in n or 'OldPlum' in n:
        return 'tree_split'
    if any(k in n for k in ['Island']):
        return 'rock'
    if any(k in n for k in ['PebbleMedallion','IceCrackPaving','CourtIce','ThreshingYard','Weave','ImperialWay','Causeway_Paving','Pearl']):
        return 'stone_pave'
    if any(k in n for k in ['CourtyardBasin','StoneTableSet','StoneBenches','DeckStoneTable','Yuetai','Qiaoti','Mouldings','Causeway_Body','TerraceHigh_Core','TerraceHigh_Top','TerraceLow_Core','TerraceLow_Top','IrrigationDitch','Well','ChanBase','StoneBeasts','ImperialRoadRelief']):
        return 'stone_base'
    if any(k in n for k in ['OuterChannel_Banks','SouthBank_Shoals']):
        return 'pebble'
    if any(k in n for k in ['DryingRack','FarmTools','Scarecrow','GourdTrellis','Trellis','FarmProps','CrabBanquet','PoetrySet','MooringPosts','Piles','BonsaiStand']):
        return 'wood_warm'
    if 'GrainSheaves' in n:
        return 'hay'
    if any(k in n for k in ['Footstool','Candlesticks','Wardrobe','CurioShelf','TableStools','WingInterior','MainAtelierInterior','MainMoonInterior','KuoLangInterior','ZhuiJinLouInterior','ServiceExtras','MainPracticeProps','MedicineTea','FlowerTools','ParrotStand','WingInterior','In_Furnish','In_Furnish','Furnish','Interior','Caisson','ExtraFurnish']):
        if 'Lantern' in n: return 'lantern'
        if 'Flower' in n and 'Tools' not in n: return 'flower_yellow'
        return 'wood_warm'
    if 'IncenseBurner' in n or 'Brazier' in n:
        return 'bronze'
    if 'SutraPillars' in n:
        return 'wood_red'
    if 'BishaChu' in n:
        return 'fabric_teal'
    if 'BishaCabinet' in n:
        return 'wood_warm'
    if 'PlanterPot' in n:
        return 'ceramic'
    if 'Penjing' in n:
        return 'shrub'
    if 'CornerPiers' in n:
        return 'stone_wall'
    if 'ArchDeck' in n:
        return 'stone_pave'
    if 'FlowerTomb' in n:
        return 'rock_moss'
    if n.startswith('FL_FieldPlots_Crops'): return 'field'
    if n.endswith('Paving'): return 'stone_pave'
    if 'ShoalFurniture' in n: return 'wood_warm'
    return None
