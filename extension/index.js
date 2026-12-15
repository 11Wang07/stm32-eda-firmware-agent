var edaEsbuildExportName = (() => {
  function collectNets(text) {
    const nets = [];
    let block = null;
    let rows = [];
    for (const raw of text.split(/\r\n|\n|\r/)) {
      const line = raw.trim();
      if (!line) continue;
      if (!block && (line === '(' || line === '[')) {
        block = line;
        rows = [];
      } else if (block && line === (block === '(' ? ')' : ']')) {
        if (block === '(') {
          if (rows.length < 2) throw new Error('网络缺少名称或端点');
          nets.push({ name: rows[0], endpoints: rows.slice(1) });
        }
        block = null;
      } else if (block) {
        if (['(', ')', '[', ']'].includes(line)) throw new Error('网表块结构异常');
        rows.push(line);
      }
    }
    if (block || !nets.length) throw new Error('未取得完整网络，请确认原理图已连接并可导出 Protel2 网表');
    return nets;
  }

  async function exportInterfaces() {
    try {
      const file = await eda.sch_ManufactureData.getNetlistFile('migration', 'Protel2');
      if (!file) throw new Error('请打开原理图并检查网表导出结果');
      const source = await file.text();
      const report = {
        format: 'stm32-eda-migrate/1',
        nets: collectNets(source),
        sourceNetlist: source,
        prompt: '$stm32-eda-migrate 请读取本清单和对应固件。逐网核对主控封装脚及连接器针号，先问清目标芯片、串口数量、输入输出、PWM、电平和保留接口。无法从网络名确定的用途标为待确认。'
      };
      await eda.sys_FileSystem.saveFile(new Blob([JSON.stringify(report, null, 2)], {type:'application/json'}), 'migration-interfaces.json');
    } catch (error) {
      await eda.sys_Dialog.showInformationMessage(String(error.message || error), '接口清单导出未完成');
    }
  }
  return { activate() {}, exportInterfaces };
})();
