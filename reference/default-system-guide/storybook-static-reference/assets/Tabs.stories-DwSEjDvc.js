import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{n,t as r}from"./Tabs-DSjRKbSL.js";var i,a,o,s,c,l,u,d,f;function p(){return(p=e((()=>{i=t(),r(),{expect:a,userEvent:o,within:s}=__STORYBOOK_MODULE_TEST__,c={title:`Components/Tabs`,component:n,parameters:{layout:`padded`}},l=[{id:`all`,label:`All`,count:12,panel:(0,i.jsx)(`p`,{children:`All users`})},{id:`active`,label:`Active`,count:9,panel:(0,i.jsx)(`p`,{children:`Active users`})},{id:`locked`,label:`Locked`,count:1,panel:(0,i.jsx)(`p`,{children:`Locked users`})},{id:`archived`,label:`Archived`,disabled:!0,panel:(0,i.jsx)(`p`,{children:`Archived`})}],u={args:{ariaLabel:`Users by status`,tabs:l},play:async({canvasElement:e})=>{let t=s(e);await o.click(t.getByRole(`tab`,{name:/All/})),await o.keyboard(`{ArrowRight}`),await a(t.getByRole(`tab`,{name:/Active/})).toHaveFocus(),await a(t.getByText(`Active users`)).toBeVisible()}},d={args:{ariaLabel:`Empty`,tabs:[{id:`a`,label:`Nothing yet`,panel:(0,i.jsx)(`p`,{children:`No records to show.`})}]}},f=[`Default`,`Empty`],u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  args: {
    ariaLabel: 'Users by status',
    tabs
  },
  play: async ({
    canvasElement
  }) => {
    const c = within(canvasElement);
    await userEvent.click(c.getByRole('tab', {
      name: /All/
    }));
    await userEvent.keyboard('{ArrowRight}');
    await expect(c.getByRole('tab', {
      name: /Active/
    })).toHaveFocus();
    await expect(c.getByText('Active users')).toBeVisible();
  }
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  args: {
    ariaLabel: 'Empty',
    tabs: [{
      id: 'a',
      label: 'Nothing yet',
      panel: <p>No records to show.</p>
    }]
  }
}`,...d.parameters?.docs?.source}}}})))()}p();export{u as Default,d as Empty,f as __namedExportsOrder,c as default};